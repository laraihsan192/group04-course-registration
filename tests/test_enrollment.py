import re
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from src import enrollment, store
from src.app import create_app
from tests.form_helpers import csrf, sign_in


class EnrollmentTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database = Path(folder.name) / "test.sqlite3"
        self.app = create_app(self.database)
        self.app.testing = True
        self.client = self.app.test_client()

    def student(self, username="leen"):
        client = self.app.test_client()
        self.assertEqual(sign_in(client, username, "demo-student" if username == "leen" else "demo123").status_code, 302)
        return client

    def action(self, client, path, *, form_page="/catalog", **fields):
        token = csrf(client.get(form_page))
        return client.post(path, data={"csrf": token, **fields}, follow_redirects=True)

    def records(self):
        with store.connect(self.database) as connection:
            return [tuple(row) for row in connection.execute(
                "SELECT student, section_id FROM enrollment ORDER BY student, section_id"
            )]

    def seats(self, section_id):
        with store.connect(self.database) as connection:
            return next(row["seats"] for row in store.search(connection, "") if row["id"] == section_id)

    def race(self, first, second):
        start = Barrier(2, timeout=5)

        def run(client, path, token):
            start.wait()
            return client.post(path, data={"csrf": token}, follow_redirects=True).data

        with ThreadPoolExecutor(max_workers=2) as workers:
            jobs = [
                workers.submit(run, client, path, csrf(client.get("/catalog")))
                for client, path in (first, second)
            ]
            return [job.result(timeout=15) for job in jobs]

    def test_register_updates_seat_count(self):
        client = self.student()
        response = self.action(client, "/register/1")
        self.assertIn(b"Registration successful.", response.data)
        self.assertIn(b"Data Structures", response.data)
        self.assertEqual(self.seats(1), 7)
        self.assertEqual(self.records(), [("leen", 1)])

    def test_missing_prerequisite_changes_no_records(self):
        client = self.student("S1003")
        response = self.action(client, "/register/1", q="cs201")
        self.assertIn(b"Missing prerequisites: CS101.", response.data)
        self.assertIn(b'value="cs201"', response.data)
        self.assertEqual((self.records(), self.seats(1)), ([], 8))

    def test_full_section_changes_no_records(self):
        client = self.student()
        self.assertIn(b"Section is full.", self.action(client, "/register/2").data)
        self.assertEqual((self.records(), self.seats(2)), ([], 0))

    def test_same_day_overlap_and_back_to_back_classes(self):
        client = self.student()
        self.action(client, "/register/1")
        self.assertIn(b"Timetable conflict with CS201 Data Structures.", self.action(client, "/register/6").data)
        self.assertIn(b"Registration successful.", self.action(client, "/register/7").data)
        self.assertEqual(self.records(), [("leen", 1), ("leen", 7)])

    def test_legacy_meeting_times_detect_overlap_and_are_normalized_on_restart(self):
        legacy_database = self.database.with_name("legacy.sqlite3")
        with sqlite3.connect(legacy_database) as connection:
            connection.execute("""CREATE TABLE meeting_time (
                id INTEGER PRIMARY KEY, section_id INTEGER NOT NULL REFERENCES section(id),
                day TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT NOT NULL,
                CHECK (start_time < end_time)
            )""")
        app = create_app(legacy_database)
        with store.connect(legacy_database) as connection:
            connection.execute("INSERT INTO course VALUES ('ART202', 'Drawing')")
            connection.execute("INSERT INTO section VALUES (8, 'ART202', '01', 5, 0)")
            connection.execute("INSERT INTO meeting_time VALUES (81, 8, 'Wednesday', '9:30', '9:45')")
        client = app.test_client()
        sign_in(client)
        self.assertIn(b"Registration successful.", self.action(client, "/register/3").data)
        self.assertIn(b"Timetable conflict with CS101", self.action(client, "/register/8").data)
        create_app(legacy_database)
        with store.connect(legacy_database) as connection:
            times = connection.execute(
                "SELECT start_time, end_time FROM meeting_time WHERE id = 81"
            ).fetchone()
            self.assertEqual(tuple(times), ("09:30", "09:45"))
            self.assertEqual([row[0] for row in connection.execute(
                "SELECT section_id FROM enrollment"
            )], [3])

    def test_new_catalog_rejects_noncanonical_meeting_times(self):
        with store.connect(self.database) as connection:
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("INSERT INTO meeting_time VALUES (81, 3, 'Wednesday', '9:30', '9:45')")

    def test_search_casefolds_accented_titles(self):
        with store.connect(self.database) as connection:
            connection.execute("INSERT INTO course VALUES ('ART202', 'Économie appliquée')")
            connection.execute("INSERT INTO section VALUES (8, 'ART202', '01', 5, 0)")
        response = self.student().get("/catalog", query_string={"q": "éConOMIe"})
        self.assertIn(b"ART202", response.data)

    def test_section_without_scheduled_meetings_can_be_registered(self):
        with store.connect(self.database) as connection:
            connection.execute("INSERT INTO course VALUES ('LAB210', 'Project Lab')")
            connection.execute("INSERT INTO section VALUES (8, 'LAB210', '01', 10, 0)")
        client = self.student()
        self.assertIn(b"To be announced", client.get("/catalog?q=LAB210").data)
        page = self.action(client, "/register/8").data
        self.assertIn(b"To be announced", page)
        self.assertIn(b"LAB210", page)
        self.assertEqual(self.records(), [("leen", 8)])

    def test_timetable_orders_meetings_and_lists_unscheduled_sections_last(self):
        with store.connect(self.database) as connection:
            connection.execute("INSERT INTO course VALUES ('LAB210', 'Project Lab')")
            connection.execute("INSERT INTO section VALUES (8, 'LAB210', '01', 10, 0)")
        client = self.student()
        for section in (8, 7, 1):
            response = self.action(client, f"/register/{section}")
            self.assertIn(b"Registration successful.", response.data)
        page = client.get("/timetable").get_data(as_text=True)
        meetings = re.findall(r"<td>(Sunday|Tuesday)</td>\s*<td>([^<]+)</td>", page)
        self.assertEqual(meetings, [
            ("Sunday", "10:00–11:15"), ("Sunday", "11:15–12:30"),
            ("Tuesday", "10:00–11:15"), ("Tuesday", "11:15–12:30"),
        ])
        self.assertGreater(page.index("To be announced"), page.rindex("11:15–12:30"))
        self.assertEqual(page.count('aria-label="Drop CS201 section 01"'), 1)
        self.assertIn('aria-label="Drop LAB210 section 01"', page)

    def test_drop_clears_the_timetable_and_releases_one_seat(self):
        client = self.student()
        self.action(client, "/register/1")
        self.assertIn(b"Data Structures", client.get("/timetable").data)
        dropped = self.action(client, "/drop/1", form_page="/timetable").data
        self.assertIn(b"Section dropped successfully.", dropped)
        self.assertIn(b"You have no enrolled classes.", dropped)
        self.assertNotIn(b"Data Structures", dropped)
        self.assertEqual((self.records(), self.seats(1)), ([], 8))
        repeated = self.action(client, "/drop/1", form_page="/timetable").data
        self.assertIn(b"You are not enrolled in this section.", repeated)
        self.assertEqual((self.records(), self.seats(1)), ([], 8))

    def test_registration_and_drop_periods_are_independent(self):
        drop_closed = create_app(self.database, registration_open=True, drop_open=False)
        client = drop_closed.test_client()
        sign_in(client)
        self.assertIn(b"Registration successful.", self.action(client, "/register/1").data)
        denied = self.action(client, "/drop/1", form_page="/timetable").data
        self.assertIn(b"Drop period is closed.", denied)
        self.assertEqual((self.records(), self.seats(1)), ([("leen", 1)], 7))

        registration_closed = create_app(self.database, registration_open=False, drop_open=True)
        client = registration_closed.test_client()
        sign_in(client)
        dropped = self.action(client, "/drop/1", form_page="/timetable").data
        self.assertIn(b"Section dropped successfully.", dropped)
        self.assertEqual((self.records(), self.seats(1)), ([], 8))

    def test_timetable_and_drop_are_scoped_to_the_signed_in_student(self):
        first = self.student()
        second = self.student("S1002")
        self.action(first, "/register/1")
        self.action(second, "/register/3")
        own = second.get("/timetable?student=leen").data
        self.assertIn(b"Programming I", own)
        self.assertNotIn(b"Data Structures", own)
        denied = self.action(second, "/drop/1", form_page="/timetable", student="leen").data
        self.assertIn(b"You are not enrolled in this section.", denied)
        self.assertEqual(self.records(), [("S1002", 3), ("leen", 1)])

    def test_concurrent_drops_release_only_one_seat(self):
        first, second = self.student(), self.student()
        self.action(first, "/register/5")
        self.assertEqual(self.seats(5), 0)
        results = self.race((first, "/drop/5"), (second, "/drop/5"))
        self.assertEqual(sum(b"Section dropped successfully." in page for page in results), 1)
        self.assertEqual(sum(b"You are not enrolled in this section." in page for page in results), 1)
        self.assertEqual((self.records(), self.seats(5)), ([], 1))

    def test_duplicate_section_and_second_section_of_same_course(self):
        client = self.student()
        self.action(client, "/register/1")
        for path in ("/register/1", "/register/2"):
            with self.subTest(path=path):
                self.assertIn(b"already enrolled in this course", self.action(client, path).data)
        self.assertEqual(self.records(), [("leen", 1)])

    def test_missing_and_out_of_range_section(self):
        client = self.student()
        self.assertIn(b"Section was not found.", self.action(client, "/register/999").data)
        self.assertEqual(self.action(client, f"/register/{2**63}").status_code, 404)
        self.assertEqual(self.records(), [])

    def test_closed_registration_preserves_existing_enrollment(self):
        self.action(self.student(), "/register/1")
        closed = create_app(self.database, registration_open=False)
        client = closed.test_client()
        sign_in(client)
        self.assertIn(b"Registration period is closed.", self.action(client, "/register/5").data)
        self.assertEqual(self.records(), [("leen", 1)])

    def test_last_seat_with_two_sign_ins(self):
        result = self.race(
            (self.student(), "/register/5"), (self.student("S1002"), "/register/5"),
        )
        self.assertEqual(sum(b"Registration successful." in page for page in result), 1)
        self.assertEqual(sum(b"Section is full." in page for page in result), 1)
        self.assertEqual((len(self.records()), self.seats(5)), (1, 0))

    def test_signed_in_student_cannot_register_for_another_student(self):
        self.action(self.student(), "/register/1")
        other = self.student("S1002")
        self.assertIn(b"Registration successful.", self.action(other, "/register/5", student="leen").data)
        self.assertEqual(self.records(), [("S1002", 5), ("leen", 1)])

    def test_anonymous_operations_require_authenticated_session(self):
        token = csrf(self.client.get("/"))
        self.assertEqual(self.client.get("/timetable").location, "/")
        for path in ("/register/1", "/drop/1"):
            response = self.client.post(path, data={"csrf": token})
            self.assertEqual((response.status_code, response.location), (303, "/"))
        self.assertEqual(self.records(), [])

    def test_all_posts_require_csrf(self):
        self.assertEqual(self.client.post("/", data={"username": "leen", "password": "demo-student"}).status_code, 400)
        client = self.student()
        for path in ("/register/1", "/drop/1", "/logout"):
            self.assertEqual(client.post(path, data={"csrf": "incorrect"}).status_code, 400)
        self.assertEqual(self.records(), [])

    def test_logout_revokes_session_and_expiry_is_enforced_server_side(self):
        client = self.student()
        response = self.action(client, "/logout")
        self.assertIn(b"Demo student sign-in", response.data)
        with store.connect(self.database) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM login_session").fetchone()[0], 0)
        client = self.student()
        with store.connect(self.database) as connection:
            connection.execute("UPDATE login_session SET expires = 0")
        self.assertEqual(client.get("/catalog").location, "/")

    def test_write_transaction_rolls_back_unexpected_error_after_insert(self):
        client = self.student()
        original = enrollment.register

        def register_then_fail(*args):
            original(*args)
            raise RuntimeError("simulated failure")

        with patch("src.enrollment.register", side_effect=register_then_fail):
            with self.assertRaisesRegex(RuntimeError, "simulated failure"):
                self.action(client, "/register/1")
        self.assertEqual((self.records(), self.seats(1)), ([], 8))

    def test_reopening_database_preserves_catalog_and_enrollment(self):
        self.action(self.student(), "/register/1")
        with sqlite3.connect(self.database) as connection:
            connection.execute("UPDATE course SET name = ? WHERE code = ?", ("Updated title", "CS201"))
        create_app(self.database)
        self.assertEqual(self.records(), [("leen", 1)])
        self.assertIn(b"Updated title", self.student().get("/catalog?q=CS201").data)

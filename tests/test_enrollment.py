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

    def action(self, client, path, **fields):
        token = csrf(client.get("/catalog"))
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
        response = self.client.post("/register/1", data={"csrf": token})
        self.assertEqual((response.status_code, response.location), (303, "/"))
        self.assertEqual(self.records(), [])

    def test_all_posts_require_csrf(self):
        self.assertEqual(self.client.post("/", data={"username": "leen", "password": "demo-student"}).status_code, 400)
        client = self.student()
        for path in ("/register/1", "/logout"):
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

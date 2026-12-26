"""Enrollment rules. Call these operations inside a SQLite write transaction."""
from src import store


class EnrollmentRejected(Exception):
    """A rule prevented the requested enrollment change."""


def verify_prerequisites(connection, student, course):
    missing = connection.execute(
        """SELECT required_code FROM prerequisite
           WHERE code = ? AND required_code NOT IN (
               SELECT code FROM passed_course WHERE student = ?
           ) ORDER BY required_code""",
        (course, student),
    ).fetchall()
    if missing:
        names = ", ".join(row["required_code"] for row in missing)
        raise EnrollmentRejected(f"Missing prerequisites: {names}.")


def check_seats(connection, section_id):
    remaining = connection.execute(
        f"SELECT {store.REMAINING} FROM section AS s WHERE s.id = ?", (section_id,)
    ).fetchone()[0]
    if remaining <= 0:
        raise EnrollmentRejected("Section is full.")


def check_conflicts(connection, student, section_id):
    conflict = connection.execute(
        """SELECT c.code, c.name
           FROM meeting_time AS proposed
           JOIN meeting_time AS existing ON proposed.day = existing.day
               AND meeting_minutes(proposed.start_time) < meeting_minutes(existing.end_time)
               AND meeting_minutes(existing.start_time) < meeting_minutes(proposed.end_time)
           JOIN enrollment AS e ON e.section_id = existing.section_id
           JOIN section AS s ON s.id = existing.section_id
           JOIN course AS c ON c.code = s.code
           WHERE proposed.section_id = ? AND e.student = ?
           ORDER BY c.code LIMIT 1""",
        (section_id, student),
    ).fetchone()
    if conflict:
        raise EnrollmentRejected(
            f"Timetable conflict with {conflict['code']} {conflict['name']}."
        )


def register(connection, student, section_id, registration_open):
    if not registration_open:
        raise EnrollmentRejected("Registration period is closed.")
    target = connection.execute(
        "SELECT code FROM section WHERE id = ?", (section_id,)
    ).fetchone()
    if target is None:
        raise EnrollmentRejected("Section was not found.")
    duplicate = connection.execute(
        """SELECT 1 FROM enrollment AS e JOIN section AS s ON s.id = e.section_id
           WHERE e.student = ? AND s.code = ?""",
        (student, target["code"]),
    ).fetchone()
    if duplicate:
        raise EnrollmentRejected("You are already enrolled in this course.")
    verify_prerequisites(connection, student, target["code"])
    check_seats(connection, section_id)
    check_conflicts(connection, student, section_id)
    connection.execute("INSERT INTO enrollment VALUES (?, ?)", (student, section_id))


def drop(connection, student, section_id, drop_open):
    if not drop_open:
        raise EnrollmentRejected("Drop period is closed.")
    deleted = connection.execute(
        "DELETE FROM enrollment WHERE student = ? AND section_id = ?",
        (student, section_id),
    )
    if not deleted.rowcount:
        raise EnrollmentRejected("You are not enrolled in this section.")

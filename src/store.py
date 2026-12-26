"""SQLite connections, demo initialization, and read queries."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from werkzeug.security import generate_password_hash

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS course (code TEXT PRIMARY KEY, name TEXT NOT NULL)",
    """CREATE TABLE IF NOT EXISTS section (
        id INTEGER PRIMARY KEY, code TEXT NOT NULL REFERENCES course(code),
        number TEXT NOT NULL, capacity INTEGER NOT NULL CHECK (capacity >= 0),
        sample_enrolled INTEGER NOT NULL CHECK (sample_enrolled BETWEEN 0 AND capacity)
    )""",
    """CREATE TABLE IF NOT EXISTS meeting_time (
        id INTEGER PRIMARY KEY, section_id INTEGER NOT NULL REFERENCES section(id),
        day TEXT NOT NULL, start_time TEXT NOT NULL, end_time TEXT NOT NULL,
        CHECK (start_time GLOB '[0-2][0-9]:[0-5][0-9]' AND start_time < '24:00'),
        CHECK (end_time GLOB '[0-2][0-9]:[0-5][0-9]' AND end_time < '24:00'),
        CHECK (start_time < end_time)
    )""",
    """CREATE TABLE IF NOT EXISTS student (
        username TEXT PRIMARY KEY, password_hash TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS prerequisite (
        code TEXT NOT NULL REFERENCES course(code),
        required_code TEXT NOT NULL REFERENCES course(code),
        PRIMARY KEY (code, required_code)
    )""",
    """CREATE TABLE IF NOT EXISTS passed_course (
        student TEXT NOT NULL REFERENCES student(username),
        code TEXT NOT NULL REFERENCES course(code),
        PRIMARY KEY (student, code)
    )""",
    """CREATE TABLE IF NOT EXISTS enrollment (
        student TEXT NOT NULL REFERENCES student(username),
        section_id INTEGER NOT NULL REFERENCES section(id),
        PRIMARY KEY (student, section_id)
    )""",
    """CREATE TABLE IF NOT EXISTS login_session (
        token TEXT PRIMARY KEY, student TEXT NOT NULL REFERENCES student(username),
        expires INTEGER NOT NULL
    )""",
    "CREATE INDEX IF NOT EXISTS enrollment_section ON enrollment(section_id)",
)

DAY_ORDER = """CASE m.day WHEN 'Sunday' THEN 0 WHEN 'Monday' THEN 1
    WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4
    WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END"""

REMAINING = """s.capacity - s.sample_enrolled -
    (SELECT COUNT(*) FROM enrollment e WHERE e.section_id = s.id)"""

SEARCH = f"""
SELECT c.code, c.name, s.id, s.number, {REMAINING} AS seats,
       (SELECT GROUP_CONCAT(label, ', ') FROM (
           SELECT m.day || ' ' || m.start_time || '-' || m.end_time AS label
           FROM meeting_time AS m WHERE m.section_id = s.id
           ORDER BY {DAY_ORDER}, m.start_time, m.id
       )) AS meetings
FROM course AS c JOIN section AS s ON s.code = c.code
WHERE INSTR(casefold_text(c.name), casefold_text(?)) > 0
   OR INSTR(casefold_text(c.code), casefold_text(?)) > 0
ORDER BY c.code, s.number, s.id
"""


def meeting_minutes(text):
    clock = datetime.strptime(text, "%H:%M")
    return clock.hour * 60 + clock.minute


@contextmanager
def connect(database):
    connection = sqlite3.connect(database, timeout=10, isolation_level=None)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.create_function("casefold_text", 1, str.casefold, deterministic=True)
        connection.create_function("meeting_minutes", 1, meeting_minutes, deterministic=True)
        yield connection
    finally:
        connection.close()


@contextmanager
def write(connection):
    connection.execute("BEGIN IMMEDIATE")
    try:
        yield
        connection.commit()
    finally:
        if connection.in_transaction:
            connection.rollback()


def initialize(database):
    seed = Path(__file__).resolve().parents[1] / "data" / "demo.sql"
    with connect(database) as connection, write(connection):
        for statement in SCHEMA:
            connection.execute(statement)
        for username, password in (
            ("leen", "demo-student"), ("S1002", "demo123"), ("S1003", "demo123"),
        ):
            if not connection.execute(
                "SELECT 1 FROM student WHERE username = ?", (username,)
            ).fetchone():
                connection.execute(
                    "INSERT INTO student VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
        # sqlite3.executescript commits implicitly. Execute each statement
        # separately so schema and seed data are installed together.
        statement = ""
        for line in seed.read_text(encoding="utf-8").splitlines(keepends=True):
            statement += line
            if sqlite3.complete_statement(statement):
                connection.execute(statement)
                statement = ""
        if statement.strip():
            raise ValueError("Incomplete demo seed statement")
        normalize_meetings(connection)


def normalize_meetings(connection):
    meetings = connection.execute("SELECT id, start_time, end_time FROM meeting_time").fetchall()
    for meeting in meetings:
        try:
            start = datetime.strptime(meeting["start_time"], "%H:%M")
            end = datetime.strptime(meeting["end_time"], "%H:%M")
            if start >= end:
                raise ValueError("start must precede end")
        except ValueError as error:
            raise ValueError(f"Invalid time range for meeting {meeting['id']}") from error
        times = (start.strftime("%H:%M"), end.strftime("%H:%M"))
        if times != (meeting["start_time"], meeting["end_time"]):
            connection.execute(
                "UPDATE meeting_time SET start_time = ?, end_time = ? WHERE id = ?",
                (*times, meeting["id"]),
            )


def search(connection, query):
    return connection.execute(SEARCH, (query, query)).fetchall()


def timetable(connection, student):
    # A left join keeps sections with meeting times still to be announced.
    return connection.execute(
        f"""WITH weekly AS (
            SELECT s.id, c.code, c.name, s.number, m.id AS meeting_id,
                   m.day, m.start_time, m.end_time, {DAY_ORDER} AS weekday,
                   CASE WHEN m.start_time IS NOT NULL
                        THEN meeting_minutes(m.start_time) END AS start_minute
            FROM enrollment AS e JOIN section AS s ON s.id = e.section_id
            JOIN course AS c ON c.code = s.code
            LEFT JOIN meeting_time AS m ON m.section_id = s.id
            WHERE e.student = ?
        )
        SELECT *, ROW_NUMBER() OVER (
                   PARTITION BY id ORDER BY weekday, start_minute, meeting_id
               ) = 1 AS first_meeting
        FROM weekly
        ORDER BY weekday, start_minute, code, id, meeting_id""",
        (student,),
    ).fetchall()

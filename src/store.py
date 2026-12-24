"""SQLite connections, demo initialization, and read queries."""
import sqlite3
from contextlib import contextmanager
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
WHERE INSTR(LOWER(c.name), LOWER(?)) > 0 OR INSTR(LOWER(c.code), LOWER(?)) > 0
ORDER BY c.code, s.number, s.id
"""


@contextmanager
def connect(database):
    connection = sqlite3.connect(database, timeout=10, isolation_level=None)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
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


def search(connection, query):
    return connection.execute(SEARCH, (query, query)).fetchall()

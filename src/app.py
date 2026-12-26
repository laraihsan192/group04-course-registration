"""Flask routes, fictional student authentication, and session handling."""
import os
import secrets
import sqlite3
from datetime import timedelta
from pathlib import Path
from time import time

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from src import enrollment, store

SESSION_SECONDS = 3600
SQLITE_MAX_ID = 2**63 - 1


def environment_flag(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    if value not in ("0", "1"):
        raise ValueError(f"{name} must be 0 or 1")
    return value == "1"


def week_grid(meetings):
    """Lay out scheduled meetings in pixels (72 per hour) for the weekly view."""
    order = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
    timed = [m for m in meetings if m["day"] in order]
    if not timed:
        return None
    first = min(m["start_minute"] for m in timed) // 60
    last = -(-max(store.meeting_minutes(m["end_time"]) for m in timed) // 60)
    days = []
    for index, name in enumerate(order):
        blocks = [
            {
                "code": m["code"], "number": m["number"],
                "start": m["start_time"], "end": m["end_time"],
                "top": (m["start_minute"] - first * 60) * 6 // 5,
                "height": (store.meeting_minutes(m["end_time"]) - m["start_minute"]) * 6 // 5,
            }
            for m in timed if m["day"] == name
        ]
        # Sunday to Thursday always show; Friday and Saturday only when used.
        if index < 5 or blocks:
            days.append({"name": name, "blocks": blocks})
    return {"days": days, "hours": range(first, last + 1), "height": (last - first) * 72}


def create_app(database=None, *, registration_open=None, drop_open=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("COURSE_APP_SECRET") or secrets.token_hex(32),
        SESSION_COOKIE_NAME="gp04_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=environment_flag("COURSE_COOKIE_SECURE", False),
        PERMANENT_SESSION_LIFETIME=timedelta(seconds=SESSION_SECONDS),
        SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=16_384,
    )
    if registration_open is None:
        registration_open = environment_flag("COURSE_REGISTRATION_OPEN", True)
    if drop_open is None:
        drop_open = environment_flag("COURSE_DROP_OPEN", True)
    database = database or os.environ.get("COURSE_DB") or Path(app.instance_path) / "catalog.sqlite3"
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    store.initialize(database)
    dummy_password_hash = generate_password_hash(secrets.token_urlsafe())

    def current_student(connection):
        token = session.get("login_token")
        if token:
            record = connection.execute(
                "SELECT student FROM login_session WHERE token = ? AND expires > ?",
                (token, int(time())),
            ).fetchone()
            if record:
                return record["student"]
        return None

    @app.context_processor
    def template_context():
        def csrf_token():
            if "csrf" not in session:
                session["csrf"] = secrets.token_urlsafe()
            return session["csrf"]

        return {
            "csrf_token": csrf_token,
            "registration_open": registration_open,
            "drop_open": drop_open,
        }

    @app.before_request
    def protect_forms():
        if request.method == "POST":
            expected = session.get("csrf")
            supplied = request.form.get("csrf", "").encode()
            if not expected or not secrets.compare_digest(expected.encode(), supplied):
                abort(400, description="This form expired or is invalid. Reload the page and try again.")

    @app.after_request
    def prevent_caching(response):
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(sqlite3.OperationalError)
    def database_error(error):
        if getattr(error, "sqlite_errorcode", None) == sqlite3.SQLITE_BUSY or str(error) == "database is locked":
            return "The registration database is busy. Try again.", 503
        app.logger.error("SQLite operation failed: %s", error)
        return "The registration database is temporarily unavailable.", 500

    @app.route("/", methods=["GET", "POST"])
    def sign_in():
        error = None
        with store.connect(database) as connection:
            if request.method == "POST":
                username = request.form.get("username", "").strip()
                password = request.form.get("password", "")
                record = connection.execute(
                    "SELECT password_hash FROM student WHERE username = ?", (username,)
                ).fetchone()
                stored_hash = record["password_hash"] if record else dummy_password_hash
                if check_password_hash(stored_hash, password) and record:
                    token = secrets.token_urlsafe()
                    now = int(time())
                    with store.write(connection):
                        connection.execute("DELETE FROM login_session WHERE expires <= ?", (now,))
                        connection.execute(
                            "DELETE FROM login_session WHERE token = ?", (session.get("login_token"),)
                        )
                        connection.execute(
                            "INSERT INTO login_session VALUES (?, ?, ?)",
                            (token, username, now + SESSION_SECONDS),
                        )
                    session.clear()
                    session.permanent = True
                    session["login_token"] = token
                    return redirect(url_for("catalog"))
                error = "Incorrect username or password. Try again."
            elif current_student(connection):
                return redirect(url_for("catalog"))
        return render_template("sign_in.html", error=error)

    @app.post("/logout")
    def sign_out():
        with store.connect(database) as connection, store.write(connection):
            connection.execute(
                "DELETE FROM login_session WHERE token = ?", (session.get("login_token"),)
            )
        session.clear()
        return redirect(url_for("sign_in"), code=303)

    @app.get("/catalog")
    def catalog():
        query = request.args.get("q", "").strip()
        with store.connect(database) as connection:
            student = current_student(connection)
            if student is None:
                return redirect(url_for("sign_in"))
            sections = store.search(connection, query)
        return render_template("catalog.html", student=student, query=query, sections=sections)

    @app.get("/timetable")
    def timetable():
        with store.connect(database) as connection:
            student = current_student(connection)
            if student is None:
                return redirect(url_for("sign_in"))
            meetings = store.timetable(connection, student)
        return render_template("timetable.html", student=student, meetings=meetings,
                               week=week_grid(meetings))

    @app.post("/register/<int:section_id>")
    def register(section_id):
        return change_enrollment(
            section_id, enrollment.register, registration_open,
            "Registration successful.", url_for("catalog", q=request.form.get("q", "")),
        )

    @app.post("/drop/<int:section_id>")
    def drop(section_id):
        return change_enrollment(
            section_id, enrollment.drop, drop_open,
            "Section dropped successfully.", url_for("timetable"),
        )

    def change_enrollment(section_id, operation, period_open, success_message, destination):
        if section_id > SQLITE_MAX_ID:
            abort(404)
        try:
            with store.connect(database) as connection, store.write(connection):
                student = current_student(connection)
                if student is None:
                    return redirect(url_for("sign_in"), code=303)
                operation(connection, student, section_id, period_open)
        except enrollment.EnrollmentRejected as error:
            flash(str(error), "error")
        else:
            flash(success_message, "success")
        return redirect(destination, code=303)

    return app

# University Course Registration System

**Group 04 · Section 2**  
**Course** — Software Engineering (CS13477), PSUT  
**Instructor** — Dr. Samer El Kababji

## Team members

- Lara Ihssan Toma 20230811
- Leen Munther Hasan 20230333
- Leen Tawfiq Hosary 20230622
- Leen Wael Albitar 20230147

## Project overview

Students can sign in, search the course catalog, compare sections, register,
view their weekly timetable, and drop sections. Registration checks prerequisites,
seat availability, and timetable conflicts. The demo uses fictional records and
separate registration and drop periods.

## Run locally

Use Python 3.11 or later. Run these commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app src.app run --host 127.0.0.1 --port 8000
```

Open [the demo](http://127.0.0.1:8000). On Windows PowerShell, activate the
environment with `.venv\Scripts\Activate.ps1`.

| Demo username | Password | Example |
| --- | --- | --- |
| `leen` | `demo-student` | Eligible for CS201 and AI301 |
| `S1002` | `demo123` | Eligible for CS201 and the last seat in STAT201 |
| `S1003` | `demo123` | Missing the CS201 prerequisite |

Search for CS201 by code or “Data Structures” by title. Section 01 has
available seats and Section 02 is full. After enrolling in CS201 Section 01, AI301 Section 01 is rejected for overlap
and CS220 Section 01 is accepted because it starts exactly when CS201 ends.
Open **My timetable** to see the enrolled meetings. Dropping a section there
removes its meetings and frees a seat in the catalog. Wide screens show a weekly grid above the list of sections.

The default demo database is `instance/catalog.sqlite3`. Set `COURSE_DB`
to a new file path for a clean demo. Set `COURSE_REGISTRATION_OPEN=0` or
`COURSE_DROP_OPEN=0` before starting Flask to close either period. Both periods
default to open. The sample accounts use local demo authentication.

## Testing and evaluation

The testing and evaluation agent runs the automated suite and summarizes the
results. The team reviews the results and walks through the main flows in a
browser before merging.

```sh
python -m unittest discover -s tests -v
```

## Architecture and diagrams

- [System architecture](docs/architecture.md) — C4 context, container and
  component views, with editable sources and rendered diagrams.
- [Use case diagram and descriptions](uml/use_cases.md) — Student goals and
  required registration checks.
- [Registration sequence](uml/register_sequence.md) and [activity](uml/rendered/registration_activity.svg) — Transaction flow and rejection paths.
- [Domain and data models](uml/data_model.md) — Domain relationships and SQLite tables.
- [Traceability](docs/traceability_matrix.md) — Requirements, use cases, implementation and tests.

## Repository structure

- `src/` contains the Flask application, SQLite access, enrollment rules, and templates.
- `data/` contains the fictional catalog seed.
- `docs/` contains the project description, requirements, design and test evidence.
- `uml/` contains editable PlantUML diagrams and SVG renders.
- `tests/` contains automated form and database integration tests.
- `prompts/` contains implementation task briefs.

## Incremental development

- [v0.1.0-design](https://github.com/laraihsan192/group04-course-registration/releases/tag/v0.1.0-design) — Reviewed design for demo sign-in and course search.
- [Sign-in and course-search prototype](https://github.com/laraihsan192/group04-course-registration/tree/feature/sign-in-course-search) — Extra progress toward `v0.1.0`. Its six baseline tests passed when rerun during reconciliation.

The `v0.1.0`, `v0.2.0`, `v0.3.0` and `v1.0.0` tags have not been created. They wait for review and merge.

## Contributions

We worked together on the first design checkpoint. Each team member
contributed to the following parts of the project.

| Team member | What they did | Commits |
| --- | --- | ---: |
| Lara Ihssan Toma | Defined the project scope and assumptions, drafted the requirements, and created the initial incremental development plan. | 6 |
| Leen Munther Hasan | Created the course and section data model, updated the architecture and incremental plan, and started the traceability matrix and development log. | 5 |
| Leen Tawfiq Hosary | Drafted the system architecture and created the use case and registration sequence diagrams. | 4 |
| Leen Wael Albitar | Updated the README, implemented demo sign-in and course search, and added automated tests. | 18 |


Counts are unique non-merge team commits reachable from the pre-integration main and sign-in feature branch tips.

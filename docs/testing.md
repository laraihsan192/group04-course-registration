# Testing and validation

Run from the repository root after installing `requirements.txt`.

```sh
python -m unittest discover -s tests -v
```

All six historical sign-in and search tests passed at the team’s PR #8 tip
(`13b6715`). The Phase 2 baseline (`c08fd6c`) passed 24 tests and a browser
walkthrough. The Phase 3 branch passed all 29 tests with Python 3.11.0.
The suite uses Flask’s HTTP test client and temporary SQLite databases.

| Test scope | Evidence |
| --- | --- |
| Sign-in and search regression | Valid and invalid sign-in, access guard, name and code matching, Unicode case folding, section details and empty results |
| Form and enrollment integration | Registration, duplicate course, unknown section, missing prerequisite, full section, named time conflict, and back-to-back acceptance |
| Boundaries and failure | Closed registration period, oversized section identifier, legacy meeting times, format validation, and forced rollback after an insert |
| Drop and timetable | Weekday and time order, empty schedules, sections awaiting meeting times, independent drop window, and exact seat release |
| Concurrent writes | One eligible student gets the last seat. Two simultaneous drops of one enrollment free only one seat. |
| Session and data isolation | Anonymous timetable and enrollment access, student-scoped queries and writes, invalid form tokens, session expiry and sign-out revocation |
| Persistence | Reopening the database preserves enrollment and existing catalog data |

The suite also covers registration for a section with times to be announced.

The [traceability matrix](traceability_matrix.md) identifies each requirement’s
design, implementation and test coverage. The [local startup instructions](../README.md#run-locally)
include demo accounts and scenarios for a browser walkthrough.

A live HTTP walkthrough used two independent demo sessions. It verified the
protected timetable, meeting order, account isolation, successful drop,
exact seat restoration, and repeated-drop rejection. An interactive browser
walkthrough of the Phase 3 flows remains pending.

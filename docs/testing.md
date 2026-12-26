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
exact seat restoration, and repeated-drop rejection.

## Phase 3 browser walkthrough

The walkthrough passed on commit `6266e8c` using a fresh demo database.

| Step | Observed result |
| --- | --- |
| Visit `/timetable` while signed out, then sign in and open **My timetable** | The app redirects to sign-in. The demo account shows an empty timetable. |
| Register for CS220 Section 01 first, then CS201 Section 01 | Sunday and Tuesday meetings appear in start-time order, with CS201 before CS220 and one **Drop** button per section. |
| Drop CS201 Section 01 from **My timetable** | The app confirms the drop, removes both CS201 meetings, and keeps both CS220 meetings. The CS201 seat count returns from 7 to 8. |
| Sign out and open the timetable under a second demo account | The second account shows an empty timetable while CS220 remains enrolled under the first account. |

## Interface update walkthrough

Code commit `56fddd5`, tested on 26 December 2026. A clean clone ran these commands with Python 3.12.3.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

All 31 tests passed. A scripted headless Chromium walkthrough (not Safari) ran the
same code at 1280 px and 375 px widths, one after the other on a disposable database.

- Invalid sign-in showed an error, and empty search and timetable states displayed.
- Full, duplicate, overlapping and missing-prerequisite requests were rejected with reasons.
- Back-to-back CS220 was accepted. The weekly grid showed Sunday and Tuesday meetings.
- Drops confirmed, and CS201 Section 01 returned to eight seats.
- Neither width scrolled sideways. Screenshots of the main states were reviewed.

Closed periods, repeated drops, student isolation and the last-seat race are covered
by the automated tests. Safari, a physical phone and a screen reader remain unchecked.

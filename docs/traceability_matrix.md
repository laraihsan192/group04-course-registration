# Group 04 — Traceability matrix

## Functional requirements × use cases

| Requirement | [UC1](use_case_descriptions.md#uc1-sign-in) | [UC2](use_case_descriptions.md#uc2-search-courses) | [UC3](use_case_descriptions.md#uc3-register-for-section) | [UC4](use_case_descriptions.md#uc4-verify-prerequisites) | [UC5](use_case_descriptions.md#uc5-check-seat-availability) | [UC6](use_case_descriptions.md#uc6-check-timetable-conflicts) | [UC7](use_case_descriptions.md#uc7-drop-section) | [UC8](use_case_descriptions.md#uc8-view-timetable) |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| FR-01 Sign in | ✓ | | | | | | | |
| FR-02 Search courses | | ✓ | | | | | | |
| FR-03 Register for section | | | ✓ | | | | | |
| FR-04 Verify prerequisites | | | Included | ✓ | | | | |
| FR-05 Check seat availability | | | Included | | ✓ | | | |
| FR-06 Check timetable conflicts | | | Included | | | ✓ | | |
| FR-07 Drop section | | | | | | | ✓ | |
| FR-08 View timetable | | | | | | | | ✓ |

Every functional requirement has a primary use case. UC3 includes UC4–UC6.

## Requirements → design → code → tests

Version numbers describe the planned increments in the [development plan](incremental_development_plan.md).
Test evidence is from the local reconciliation branch. See the [test record](testing.md).

| Requirement | Use case and design | Increment | Implementation | Tests |
| --- | --- | --- | --- | --- |
| FR-01 | UC1 · [Web components](../uml/rendered/component_app.svg) | 0.1 | [app.py](../src/app.py) · sign-in, sign-out, session lookup | [Auth and catalog tests](../tests/test_auth_catalog.py) · valid/invalid sign-in, catalog guard. [Enrollment tests](../tests/test_enrollment.py) · logout and expiry. |
| FR-02 | UC2 · [Data model](../uml/rendered/data_model.svg) | 0.1 | [app.py](../src/app.py) · catalog. [store.py](../src/store.py) · search and seat counts | [Auth and catalog tests](../tests/test_auth_catalog.py) · search by code/name, section details, empty results. [Enrollment tests](../tests/test_enrollment.py) · sections with times to be announced and refreshed seat counts. |
| FR-03 | UC3 · [Sequence](../uml/rendered/registration_sequence.svg), [activity](../uml/rendered/registration_activity.svg) | 0.2 | [app.py](../src/app.py) and [enrollment.py](../src/enrollment.py) · register | [Enrollment tests](../tests/test_enrollment.py) · success, closed period, unknown section, duplicate section/course, and rollback. |
| FR-04 | UC4 via UC3 · [Registration activity](../uml/rendered/registration_activity.svg) | 0.2 | [enrollment.py](../src/enrollment.py) · verify_prerequisites | [Enrollment tests](../tests/test_enrollment.py) · missing prerequisite leaves records unchanged. |
| FR-05 | UC5 via UC3 · [Registration sequence](../uml/rendered/registration_sequence.svg) | 0.2 | [enrollment.py](../src/enrollment.py) · check_seats. [store.py](../src/store.py) · remaining seats | [Enrollment tests](../tests/test_enrollment.py) · full section and updated seat counts. |
| FR-06 | UC6 via UC3 · [Registration activity](../uml/rendered/registration_activity.svg) | 0.2 | [enrollment.py](../src/enrollment.py) · check_conflicts | [Enrollment tests](../tests/test_enrollment.py) · named overlapping course and accepted back-to-back meetings. |
| FR-07 | UC7 · [Drop sequence](../uml/rendered/drop_sequence.svg), [state](../uml/rendered/enrollment_state.svg) | 0.3 | Planned | Planned · seat release, closed drop period, and ownership. |
| FR-08 | UC8 · [Data model](../uml/rendered/data_model.svg), [timetable flow](use_case_descriptions.md#uc8-view-timetable) | 0.3 | Planned | Planned · weekday and time order, empty timetable, and isolation. |
| NFR-01 | UC1, UC3, UC7, UC8 · [Web components](../uml/rendered/component_app.svg) | 0.1–0.3 | [app.py](../src/app.py) · session lookup and CSRF check. [enrollment.py](../src/enrollment.py) · student-scoped registration. Drop and timetable isolation planned for 0.3. | [Enrollment tests](../tests/test_enrollment.py) · anonymous registration, account isolation during registration, invalid form token, logout, and expiry. |
| NFR-02 | UC3 and UC5 · [Registration sequence](../uml/rendered/registration_sequence.svg) | 0.2 | [store.py](../src/store.py) · write transaction. [enrollment.py](../src/enrollment.py) · check and insert | [Enrollment tests](../tests/test_enrollment.py) · two clients contend for the final seat and exactly one succeeds. |

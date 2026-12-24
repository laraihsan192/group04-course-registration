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

## Design evidence and acceptance test plan

The [incremental plan](incremental_development_plan.md) links the working
pull requests. The status column below describes the Phase 1 design package.

| Requirement | Use case and design evidence | Planned implementation and acceptance check | Status |
| --- | --- | --- | --- |
| FR-01 | UC1 · [Component view](../uml/rendered/component_app.svg) | Flask session routes. Verify correct and incorrect credentials and sign-out. | Designed |
| FR-02 | UC2 · [Data model](../uml/rendered/data_model.svg) | Catalog search. Verify code, title, accented case variants, empty results and section information. | Designed |
| FR-03 | UC3 · [Sequence](../uml/rendered/registration_sequence.svg), [activity](../uml/rendered/registration_activity.svg) | Enrollment routes and rules. Verify confirmation, seat change, closed period, invalid section and duplicate course. | Designed |
| FR-04 | UC4 via UC3 · [Activity](../uml/rendered/registration_activity.svg) | Prerequisite check. Verify a missing prerequisite is named and no enrollment is created. | Designed |
| FR-05 | UC5 via UC3 · [Sequence](../uml/rendered/registration_sequence.svg) | Capacity check. Verify a full section refuses enrollment and a successful registration consumes one seat. | Designed |
| FR-06 | UC6 via UC3 · [Activity](../uml/rendered/registration_activity.svg) | Compare numeric meeting times. Verify overlap, adjacent meetings and legacy time formats. | Designed |
| FR-07 | UC7 · [Drop sequence](../uml/rendered/drop_sequence.svg) | Planned enrollment removal. Verify seat release, closed drop period and account ownership. | Designed |
| FR-08 | UC8 · [Data model](../uml/rendered/data_model.svg) | Planned timetable query. Verify weekday/time order, empty schedules and account isolation. | Designed |
| NFR-01 | UC1, UC3, UC7, UC8 · [Component view](../uml/rendered/component_app.svg) | Resolve the authenticated student on the server. Verify anonymous and cross-account cases for each working increment. | Designed |
| NFR-02 | UC3 and UC5 · [Sequence](../uml/rendered/registration_sequence.svg) | Lock capacity check and write in one SQLite transaction. Two eligible students contend for one seat and exactly one receives it. | Designed |

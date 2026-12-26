# Group 04 — University Course Registration System

## Scope and stakeholders

Students are the system’s direct users. They build a weekly timetable for one
semester by finding and comparing course sections, registering, and dropping
sections. The university registrar and instructors are stakeholders who rely on
accurate registration records. This student-facing demo uses fictional accounts,
courses, and enrollment records. Registration and drop are controlled by
independent open/closed settings for the demo semester.

## Functional requirements

FR-01 through FR-08 describe implemented flows on the Phase 3 branch. The
incremental development plan records their review and version checkpoints.

| ID | Requirement | Acceptance criteria | Use case |
| --- | --- | --- | --- |
| FR-01 | The system shall sign in students using demo accounts. | Valid credentials open the catalog with an authenticated session. Invalid credentials show a sign-in error and allow a retry. Signing out ends the session. | [UC1](use_case_descriptions.md#uc1-sign-in) |
| FR-02 | The system shall let a signed-in student search courses by code or name. | A Unicode case-insensitive substring search shows matching sections with meeting times and available seats. An empty query shows the catalog. A query with zero matches shows an empty-result message. A section awaiting a schedule is marked “To be announced.” | [UC2](use_case_descriptions.md#uc2-search-courses) |
| FR-03 | The system shall register a signed-in student in one section of a course when registration is open and the applicable checks pass. | A successful request saves the enrollment and shows a confirmation in the catalog. Available seats decrease by one. A closed period, unknown section, duplicate course enrollment, or failed validation produces a reason with no enrollment or seat change. | [UC3](use_case_descriptions.md#uc3-register-for-section) |
| FR-04 | The system shall verify that the student has passed every prerequisite for the selected course. | Registration proceeds if all prerequisites are satisfied. If any are missing, the system lists their course codes and rejects registration. | [UC4](use_case_descriptions.md#uc4-verify-prerequisites), included in UC3 |
| FR-05 | The system shall check section capacity before confirming an enrollment. | Available seats equal capacity minus preseeded sample occupancy and active demo enrollments. A section with zero available seats rejects registration with a full-section message. | [UC5](use_case_descriptions.md#uc5-check-seat-availability), included in UC3 |
| FR-06 | The system shall reject a section whose scheduled meeting overlaps an existing meeting on the student’s timetable. | Compare scheduled times as minutes from midnight. On the same weekday, each meeting must start before the other ends for a conflict. Sections with times to be announced participate once their meetings are scheduled. The rejection names a conflicting course. Meetings that share only a boundary time are accepted. | [UC6](use_case_descriptions.md#uc6-check-timetable-conflicts), included in UC3 |
| FR-07 | The system shall let a signed-in student drop their own enrollment when the drop period is open. | The system removes the enrollment and its meetings from the timetable, frees one seat, and confirms the drop. A closed period or absence of the student’s enrollment produces a reason with no enrollment or seat change. | [UC7](use_case_descriptions.md#uc7-drop-section) |
| FR-08 | The system shall display the signed-in student’s current weekly timetable. | Each scheduled meeting displays its course, section, weekday, and time. Entries are ordered Sunday through Saturday, then by start time. Sections awaiting a schedule appear after scheduled meetings. A student with zero enrollments sees an empty-timetable message. | [UC8](use_case_descriptions.md#uc8-view-timetable) |

## Non-functional requirements

| ID | Requirement | Acceptance criteria |
| --- | --- | --- |
| NFR-01 | The system shall isolate each student’s timetable and enrollment changes to that student’s authenticated session. | Unauthenticated attempts to view a timetable or change an enrollment cannot retrieve or change student records. A second account cannot obtain another student’s timetable, drop their enrollment, or register on their behalf by changing submitted fields. |
| NFR-02 | The system shall maintain section capacity under concurrent enrollment requests. | Given a section with one available seat and two eligible students requesting it concurrently, one registration succeeds, the other sees a full-section rejection, and the committed enrollment count consumes exactly one seat. A rejected request leaves the enrollment and seat count unchanged. |

See the [use case descriptions](use_case_descriptions.md) for scenarios and
alternate flows, and the [traceability matrix](traceability_matrix.md) for
design, code, and test evidence.

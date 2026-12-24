# Group 04 — Use case descriptions

The [use case diagram](../uml/rendered/use_cases.svg) shows five student goals
and three checks included by registration. The checks run in order after the
session, period, section, and duplicate-course checks. A rejection ends the
request at the first failed check. The Student is the only direct actor.

## UC1 Sign In

- **Primary actor** — Student. **Requirement** — FR-01.
- **Precondition** — A demo account exists.
- **Trigger** — The student submits the sign-in form.
- **Success postcondition** — A one-hour server-side session is created and the
  student reaches the catalog.

1. The student enters a username and password.
2. The system verifies the form token and credentials.
3. The system replaces any session associated with that browser and opens the catalog.

**Alternatives.** 2a. Invalid credentials show a generic error and allow a
retry. 2b. An invalid form asks the student to reload. 3a. When the student
signs out, the system revokes the session and opens the sign-in page.

## UC2 Search Courses

- **Primary actor** — Student. **Requirement** — FR-02.
- **Precondition** — The student has an active session.
- **Trigger** — The student opens the catalog or submits a search.
- **Success postcondition** — The catalog shows matching sections.

1. The student opens the catalog or enters part of a code or name.
2. The system uses Unicode case folding to match course names and codes.
3. The system lists sections, meetings and available seats. Sections with no
   scheduled meetings display “To be announced.”

**Alternatives.** 1a. An expired session redirects to sign-in. 2a. An empty
query matches the entire catalog. 3a. Zero matches shows an empty-result message.

## UC3 Register for Section

- **Primary actor** — Student. **Requirements** — FR-03 through FR-06 and NFR-01 through NFR-02.
- **Precondition** — The student is signed in and has selected a section from the catalog.
- **Trigger** — The student clicks Register for the selected section.
- **Success postcondition** — Exactly one new enrollment exists for the student and
  section and the available seat count decreases by one.

1. The system verifies the form token and starts a SQLite write transaction.
2. The system resolves the student from the active session and checks the
   registration period, section existence, and duplicate course enrollment.
3. The system includes UC4 Verify Prerequisites.
4. The system includes UC5 Check Seat Availability.
5. The system includes UC6 Check Timetable Conflicts.
6. The system inserts the enrollment, commits, and redirects to the catalog
   with a confirmation and the current seat count.

**Alternatives.** 1a. An invalid form is rejected. 2a. An inactive session opens
sign-in. 2b. A closed period, missing section, or duplicate enrollment produces
a reason. 3a–5a. The first failed included check produces its specific
rejection. Rejections leave seat counts and enrollments unchanged.

## UC4 Verify Prerequisites

- **Invoked by** — UC3. **Requirement** — FR-04.
- **Precondition** — The signed-in student and target course are known.
- **Trigger** — UC3 checks prerequisites.
- **Success postcondition** — All required courses have been passed.

1. The system reads the target course’s prerequisites.
2. The system compares them with the student’s passed courses and returns success
   if every prerequisite is satisfied.

**Alternative.** 2a. The system lists the missing course codes and rejects registration.

## UC5 Check Seat Availability

- **Invoked by** — UC3. **Requirements** — FR-05 and NFR-02.
- **Precondition** — UC3 holds the SQLite write transaction.
- **Trigger** — UC3 checks the selected section’s capacity.
- **Success postcondition** — At least one seat remains while the transaction is active.

1. The system reads the section’s capacity, sample occupancy, and active
   enrollment count.
2. The system computes remaining seats and returns success if the result is positive.

**Alternative.** 2a. No seat remains. The system reports that the section is full.

## UC6 Check Timetable Conflicts

- **Invoked by** — UC3. **Requirement** — FR-06.
- **Precondition** — The student and target section are known.
- **Trigger** — UC3 checks the student’s timetable.
- **Success postcondition** — No known proposed meeting overlaps an existing meeting.

1. The system compares the target section’s scheduled meetings with the same
   weekday’s meetings from the student’s active enrollments.
2. The system converts scheduled times to minutes from midnight. A pair overlaps
   when each meeting starts before the other ends. If no known pair overlaps,
   validation succeeds.

**Alternative.** 2a. An overlap is found. The system names a conflicting course
and rejects registration.

## UC7 Drop Section

*Planned Phase 3 flow.*

- **Primary actor** — Student. **Requirements** — FR-07 and NFR-01.
- **Precondition** — The student is signed in and has selected a section on their timetable.
- **Trigger** — The student clicks Drop.
- **Success postcondition** — The student’s enrollment is removed and one seat is available again.

1. The system verifies the form token and starts a SQLite write transaction.
2. The system resolves the student from the active session and checks the drop period.
3. The system deletes the enrollment for that student and section, commits, and
   redirects to the timetable with a confirmation.

**Alternatives.** 1a. An invalid form is rejected. 2a. An inactive session opens
sign-in. 2b. A closed period produces a rejection. 3a. If the selected
enrollment is absent, the system reports it and changes no records.

## UC8 View Timetable

*Planned Phase 3 flow.*

- **Primary actor** — Student. **Requirements** — FR-08 and NFR-01.
- **Precondition** — The student has an active session.
- **Trigger** — The student opens My timetable.
- **Success postcondition** — The system displays the student’s current timetable.

1. The system queries the active enrollments belonging to the signed-in student.
2. The system displays their meetings Sunday through Saturday and by start time,
   followed by sections with meetings to be announced.

**Alternatives.** 1a. An inactive session opens sign-in. 2a. If the student has
zero enrollments, the system shows an empty-timetable message.

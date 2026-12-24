# Group 04 — System architecture

The student uses a browser to sign in, search courses and register. The Phase 1
model includes planned drop and timetable flows. Flask handles HTTP requests and renders
Jinja templates. A local SQLite database stores the fictional catalog,
student sessions, prerequisites and active enrollments for one demo semester.
Demo sign-in is local. It has no dependency on the university’s identity service.

## Architecture views

| View | What it explains | Editable | Render |
| --- | --- | --- | --- |
| C4 Level 1 | The Student’s relationship to the registration system | [PlantUML](../uml/c4_context.puml) | [SVG](../uml/rendered/c4_context.svg) |
| C4 Level 2 | The Flask/Jinja server and SQLite store inside the system boundary | [PlantUML](../uml/c4_container.puml) | [SVG](../uml/rendered/c4_container.svg) |
| Component view | How the server’s routes, templates, enrollment rules, and data access collaborate | [PlantUML](../uml/component_app.puml) | [SVG](../uml/rendered/component_app.svg) |
| Deployment | The browser and Flask process share one demo machine and use localhost HTTP | [PlantUML](../uml/deployment.puml) | [SVG](../uml/rendered/deployment.svg) |

The browser runs on the student’s computer and displays server-rendered HTML.
The registrar and instructors are stakeholders. The current demo exposes its
flows to the Student actor.

## Interaction, structure and behavior

| View | What it explains | Editable | Render |
| --- | --- | --- | --- |
| Use cases | Student goals and included registration checks | [PlantUML](../uml/use_cases.puml) | [SVG](../uml/rendered/use_cases.svg) |
| Registration sequence | HTTP form, session, validation order and SQLite transaction | [PlantUML](../uml/registration_sequence.puml) | [SVG](../uml/rendered/registration_sequence.svg) |
| Registration activity | Student and system actions, guards and rejection paths | [PlantUML](../uml/registration_activity.puml) | [SVG](../uml/rendered/registration_activity.svg) |
| Drop sequence | Planned ownership and period checks and transactional removal | [PlantUML](../uml/drop_sequence.puml) | [SVG](../uml/rendered/drop_sequence.svg) |
| Enrollment state | State derived from an enrollment row, with a planned drop transition | [PlantUML](../uml/enrollment_state.puml) | [SVG](../uml/rendered/enrollment_state.svg) |
| Class and module model | Domain attributes and multiplicities, plus the implementing Python module operations | [PlantUML](../uml/class_model.puml) | [SVG](../uml/rendered/class_model.svg) |
| SQLite data model | Persisted tables, keys and relationships | [PlantUML](../uml/data_model.puml) | [SVG](../uml/rendered/data_model.svg) |

## Component responsibilities

- [Routes](../src/app.py) verify form tokens, check session expiry, dispatch
  student requests, and render or redirect. Sessions use an HTTP-only,
  SameSite=Strict cookie with a one-hour server-side record. Logout revokes the
  record.
- [Enrollment rules](../src/enrollment.py) check the active period, duplicate
  enrollment, prerequisites, capacity and timetable conflicts before inserting.
- [Store](../src/store.py) manages SQLite connections and translates enrollment
  records into catalog availability. A write transaction
  acquires the database writer lock before the session and enrollment checks.
  Available seats are computed from capacity, the preseeded baseline occupancy,
  and active enrollments. There is no independently updated seat counter. The
  store normalizes legacy meeting times at startup. Catalog matching uses Unicode
  case folding and overlap checks compare numeric clock times.
- [Templates](../src/templates/) show demo sign-in, the catalog, and registration feedback.

Render from the repository root with PlantUML 1.2026.1 and its bundled C4 library.

```sh
plantuml -failfast2 -tsvg -o rendered uml/*.puml
```

# Group 04 — Registration sequence

![Registration sequence diagram](rendered/registration_sequence.svg)

[UC3](../docs/use_case_descriptions.md#uc3-register-for-section) uses one
SQLite write transaction to check requirements and insert the enrollment.
The writer lock prevents concurrent requests from claiming the same last seat.
A rejection returns its reason and leaves enrollment records unchanged.

[Editable PlantUML source](registration_sequence.puml)

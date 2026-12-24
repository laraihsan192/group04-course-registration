# Testing and validation

Run from the repository root after installing `requirements.txt`.

```sh
python -m unittest discover -s tests -v
```

The six historical sign-in and search tests were rerun at the team’s PR #8
tip (`13b6715`). All six passed. After the review fixes, the integrated suite
passed all 24 tests with Python 3.11.0. The integrated tests use Flask’s HTTP
test client and temporary SQLite databases.

| Test scope | Evidence |
| --- | --- |
| Sign-in and search regression | Valid and invalid sign-in, access guard, name and code matching, Unicode case folding, section details and empty results |
| Form and enrollment integration | Registration, duplicate course, unknown section, missing prerequisite, full section, named time conflict, and back-to-back acceptance |
| Boundaries and failure | Closed registration period, oversized section identifier, legacy meeting times, format validation, and forced rollback after an insert |
| Concurrent writes | Two accounts contest the last available seat and exactly one receives it |
| Session and data isolation | Anonymous request rejection, student-scoped records, invalid form tokens, session expiry and sign-out revocation |
| Persistence | Reopening the database preserves enrollment and existing catalog data |

The suite also covers registration for a section with times to be announced.

The [traceability matrix](traceability_matrix.md) identifies each requirement’s
design, implementation and test coverage. The [local startup instructions](../README.md#run-locally)
include demo accounts and scenarios for a browser walkthrough.

A standalone interactive browser walkthrough remains pending. The automated
tests exercised forms, redirects, sessions, and responses through Flask’s
HTTP test client.

# Phase 1 corrections and Phase 2 registration

**Agent** — Codex. **Version scope** — Phase 1 design repairs and Phase 2
sign-in, course search, and registration. The version scope refers to the
[development plan](../docs/incremental_development_plan.md).

## Instructions received

- Reconcile the proposed ZIP with the actual Git history and preserve the
  better existing implementation.
- Focus Phase 1 on all eight FR-to-use-case mappings, use case descriptions,
  C4 and UML views, the data model, sequence and behavior diagrams, and the
  traceability matrix.
- Review the correctness of the functional and non-functional requirements
  using SmartLib and the supplied course slides. Fix logic issues identified
  in the review.
- Integrate sign-in and course search and implement registration with
  prerequisites, capacity and timetable-conflict validation. Publish only Phase 1
  designs and Phase 2 implementation.

## Outputs and acceptance

All eight [functional requirements](../docs/requirements.md) have an explicit
use case and acceptance criteria. Both non-functional requirements have
testable outcomes. The [architecture](../docs/architecture.md) describes the
actual Flask and SQLite design. The [traceability matrix](../docs/traceability_matrix.md)
connects requirements to designs, implementation and tests. The
[test record](../docs/testing.md) records the baseline and integrated runs
and the browser verification limitation.

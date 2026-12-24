# Group 04 — AI Development Log

We’ll record each significant coding-agent task here. The first planned
task is to build and test demo sign-in and course search for `v0.1.0`.

| Version | Agent Task / Prompt Ref. | Changed Modules | Issues / Corrections | Student Review |
| --- | --- | --- | --- | --- |

Add an entry after each task. Include the coding agent used, a link to
the prompt in `prompts/`, the related pull request, and the reviewer’s findings.

## Reconciliation evidence

| Version scope | Agent task | Modules and models | Corrections and verification | Student review |
| --- | --- | --- | --- | --- |
| Phase 1 design and Phase 2 registration | [Codex reconciliation task](../prompts/phase1-phase2-reconciliation.md) | `src/`, `tests/`, `uml/`, requirements and traceability | Retained Flask and cases from [prototype PR #8](https://github.com/laraihsan192/group04-course-registration/pull/8). Added required validation and atomic seat checks. Corrected catalog display for sections awaiting meeting times and out-of-range section IDs. Reran baseline and integrated tests and rendered eleven diagrams. | Pending team review |

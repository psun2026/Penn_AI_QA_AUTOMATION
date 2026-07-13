# SOP Index

This directory holds repeatable operating procedures for maintaining and extending
the Trackify mobile QA framework.

Use this boundary:

- `data/scenarios/`: user-maintained Gherkin feature files.
- `data/*.csv`: user-maintained scenario data.
- `sop/`: process documents for humans and future AI skills.
- `scripts/`: executable helper scripts called by SOPs or skills.
- `tests/`, `ui/`, `lib/`: generated or infrastructure-heavy automation code.

Available SOPs:

- [Generate Feature And Data](generate-feature-and-data.md)
- [Generate Test Scaffold](generate-test-scaffold.md)
- [Generate Framework Code](generate-framework.md)
- [Prepare Test Environment](prepare-test-env.md)
- [Run Tests And Reports](run-tests-and-report.md)
- [Logging](logging.md)

Operational rules:

- Keep scenario language business-focused and stable.
- Keep CSV rows explicit, with a meaningful `case_id`.
- Prefer updating SOPs before adding new scripts or skill behavior.
- Treat generated test files as replaceable only when using explicit generator flags.

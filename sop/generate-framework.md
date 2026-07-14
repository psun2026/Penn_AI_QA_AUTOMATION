# Generate Framework Code

Purpose: add or extend automation framework code when new scenarios require new
screen interactions, business workflows, fixtures, or reporting behavior.

Inputs:

- Feature files under `data/scenarios/`.
- CSV data under `data/`.
- Existing automation code under `tests/`, `ui/`, and `lib/`.

Outputs:

- Page objects under `ui/pages/`.
- Locators under `ui/locators/`.
- Business flows under `ui/flows/`.
- Fixtures and hooks under `tests/conftest.py`.
- Focused utility helpers under `lib/`.

Procedure:

1. Read the target scenario and CSV data first.
2. Reuse existing page, locator, flow, and fixture patterns.
3. Put screen-level actions in page objects.
4. Put cross-screen business workflows in flow classes.
5. Keep tests focused on Given/When/Then orchestration through fixtures.
6. Keep assertion values in `data/*.csv` `expected_*` columns; flow/page code should consume those values.
7. Add assertion mechanics at the highest reliable level: flow first, page helper second.
8. Add screenshots or Allure attachments when they improve failure diagnosis.
9. Run static checks and collection:

```powershell
python -m compileall tests ui lib
python -m pytest tests --collect-only -q
```

Guardrails:

- Do not put Appium locator details directly in test methods.
- Do not hardcode business assertion text, amounts, or validation messages in tests.
- Do not duplicate swipe, tap, wait, or screenshot utilities if a helper already exists.
- Do not overwrite user-authored test logic without explicit intent.

Future skill target:

- Given a scenario and failing or missing scaffold, generate the minimal page, flow, fixture, and CSV-driven assertion code required to execute it.

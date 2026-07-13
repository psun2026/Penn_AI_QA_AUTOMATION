# Trackify Mobile QA Automation Challenge

This repository contains a focused mobile QA automation solution for the DASH QA Automation Engineer code challenge.

The app under test is Trackify, a Flutter offline personal-finance tracker. The goal is not exhaustive coverage. The goal is to show practical test design, maintainable Appium automation structure, clear reporting, and a controlled AI-assisted workflow.

## Recommended Workflow

Start here when adding or maintaining automation coverage.

1. Prepare the local test environment.

   Create a Python virtual environment and install dependencies. This keeps
   dependency versions identical across the team. An AI assistant can perform
   these steps for you — just ask.

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

   Then install Android SDK tools, Appium, and the UiAutomator2 driver. Put
   the Trackify APK at `apps/app-release.apk`, or set
   `TRACKIFY_ANDROID_APP` to the APK path.

   Useful commands:

   ```bash
   npm install -g appium
   appium driver install uiautomator2
   python lib/tools/check_environment.py
   ```

   Detailed SOP: `sop/prepare-test-env.md`.

2. Define user-maintained scenarios and expected results.

   Add or update Gherkin scenarios under `data/scenarios/`, then add matching
   CSV rows under `data/`. Keep test inputs and expected UI results in the CSV.
   Use `expected_*` columns for assertions, and separate multiple expected values
   with `|`.

   Example:

   ```text
   expected_transaction_values=12.50|Food|Lunch
   ```

   Detailed SOP: `sop/generate-feature-and-data.md`.

3. Generate or refresh pytest skeletons.

   Use the BDD generator when a scenario exists but the pytest shell does not.
   Generated tests should stay thin: they orchestrate Given/When/Then steps and
   call flow fixtures.

   ```bash
   python scripts/generate_from_bdd.py --dry-run
   python scripts/generate_from_bdd.py
   ```

   Detailed SOP: `sop/generate-test-scaffold.md`.

4. Review page elements before finalizing automation code.

   Some Flutter/Appium elements are not obvious from generated code. Use a live
   emulator, screenshots, and page source to confirm important labels, buttons,
   text fields, and scroll behavior before writing or accepting locators.

   User review is expected when AI cannot confidently identify the correct
   element or when multiple similar elements exist.

5. Implement or update the framework layer.

   Put screen-level actions in `ui/pages/`, locators in `ui/locators/`, and
   business workflows in `ui/flows/`. Keep reusable platform mechanics in
   `lib/`. Tests should not contain Appium locator details or hardcoded business
   assertion text.

   Detailed SOP: `sop/generate-framework.md`.

6. Run tests and review reports.

   Start with collection, then run the narrowest useful pytest target. Use Allure,
   screenshots, page source, `reports/logs/framework.log`, and
   `reports/appium-auto.log` to diagnose failures.

   ```bash
   python -m pytest tests --collect-only -q
   python -m pytest
   ```

   Detailed SOP: `sop/run-tests-and-report.md`.

## Scope

Primary automation target:

- Android app via Appium 2 and UiAutomator2

Core flows selected for the first pass:

- Transactions: add expense transactions, validate amount rules, verify list/dashboard impact
- Categories: create custom categories and use them when recording transactions

Out of scope for the first pass:

- Login/logout, because Trackify appears to be an offline local app rather than an account-based product
- SMS import, because it requires device SMS setup and permissions
- App Lock, because it depends on OS-level lock/biometric behavior
- Deep backup/export assertions, because file picker and filesystem flows are high-noise for a short challenge
- iOS execution on this Windows machine

## Architecture

The framework is intentionally small and split by responsibility:

```text
Penn_AI_QA_AUTOMATION/
|-- data/                  # user-maintained test data and scenarios
|   |-- scenarios/         # Gherkin feature files
|   `-- *.csv              # scenario data
|-- sop/                   # operating procedures for humans and AI skills
|-- scripts/               # executable helper scripts
|-- lib/
|   |-- mobile/            # Appium driver and BasePage
|   |-- utils/             # waits, screenshots, reusable helpers
|   `-- tools/             # local environment checks and maintenance scripts
|-- ui/
|   |-- locators/          # Trackify-specific element locators
|   |-- pages/             # page/screen objects
|   `-- flows/             # cross-page business workflows
|-- tests/
|   |-- categories/        # category test cases
|   `-- transactions/      # transaction test cases
|-- capabilities.py        # project-specific Appium capabilities
`-- pytest.ini
```

Import rule:

- Public reusable code uses `lib.<capability>.*`.
- Project UI code uses `ui.*`.
- Tests should call flow fixtures for business scenarios; flow and page code owns page-level operations.

SOP rule:

- Repeatable workflows live in `sop/`.
- Executable helpers live in `scripts/`.
- Future AI skills should read the relevant SOP first, then call scripts or edit generated code as needed.

User-maintained input rule:

- Scenario data is maintained as CSV under `data/`.
- Business scenarios are maintained as Gherkin feature files under `data/scenarios/`.
- pytest fixtures load CSV rows and pass row dictionaries into flow methods.
- Tests should not parse data files directly or split row fields into page calls.
- Business assertions should be data-owned: keep expected UI text, amounts, and validation
  messages in `expected_*` CSV columns instead of hardcoding them in tests.
- When one assertion needs multiple visible values, separate them with `|`, for example
  `expected_transaction_values=12.50|Food|Lunch`.

Current assertion columns:

| CSV | Column | Meaning |
| --- | --- | --- |
| `data/transactions.csv` | `expected_transaction_values` | Values that must appear in the transaction list |
| `data/transactions.csv` | `expected_monthly_total` | Amount text expected on the dashboard monthly total |
| `data/transactions.csv` | `expected_validation_messages` | Alternative validation messages; assertion passes if any appears |
| `data/categories.csv` | `expected_category_values` | Values that must appear in the category list |
| `data/category_transactions.csv` | `expected_transaction_values` | Values that must appear after saving a transaction with a custom category |

## Repository Hygiene

The provided challenge PDF and app binaries are treated as third-party/confidential artifacts.

By default, the current capabilities file expects the Android APK at:

```text
apps/app-release.apk
```

If this file is missing, the framework fails fast with a setup message instead
of letting Appium fail during session creation. For team consistency, keep the
APK under the project root `apps/` folder unless you intentionally override the
path. If `TRACKIFY_ANDROID_APP` still points to an old `back/apps/...` path,
rerun `scripts\configure-windows-user-env.ps1` or update the variable.

or point to it explicitly with:

```bash
TRACKIFY_ANDROID_APP=/absolute/path/to/app-release.apk
```

## Setup

Install:

- Python 3.11+
- Node.js / npm
- Android Studio
- Android SDK Platform Tools
- Android Emulator
- Appium 2
- UiAutomator2 Appium driver

Create a Python virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

> The `.venv/` directory is git-ignored and stays local to your machine.
> Activate it before running any `pip install` or `pytest` command.
>
> **AI-assisted setup:** An AI assistant (e.g. WorkBuddy) can create the venv
> and install dependencies for you — you do not need to run these commands
> manually unless you prefer to. See `sop/prepare-test-env.md` section 1 for
> full details including PyCharm interpreter configuration and troubleshooting.

In PyCharm, point the project interpreter to `.venv\Scripts\python.exe`
(File > Settings > Project > Python Interpreter) so the IDE uses the same
environment as the command line.

Install Appium:

```bash
npm install -g appium
appium driver install uiautomator2
```

Verify local tools:

```bash
adb version
emulator -list-avds
appium --version
appium driver list --installed
```

Or run the repository environment check:

```bash
python lib/tools/check_environment.py
```

For Windows/PyCharm one-click runs, set the project user environment variables once:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\configure-windows-user-env.ps1
```

Restart PyCharm after running the script so the IDE can read the updated Windows user environment.

Appium startup is handled by the pytest session fixture by default. If `APPIUM_AUTO_START=1`,
the framework checks `APPIUM_SERVER_URL` and starts `appium` automatically when the server is not
reachable.

Default runtime artifact paths:

| Artifact | Default path |
| --- | --- |
| Appium auto-start log | `reports/appium-auto.log` |
| Framework runtime log | `reports/logs/framework.log` |
| Allure results | `reports/allure-results` |
| Failure screenshots | `reports/screenshots/` |
| Failure page source | `reports/page-source/` |

Logging and Appium environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `APPIUM_LOG_PATH` | `reports/appium-auto.log` | Appium process stdout/stderr when auto-started |
| `TRACKIFY_LOG_DIR` | `reports/logs` | Directory for framework logs |
| `TRACKIFY_LOG_FILE` | `framework.log` | Main framework log filename |
| `TRACKIFY_LOG_LEVEL` | `INFO` | Use `DEBUG` for waits, taps, swipes, and page source checks |
| `TRACKIFY_ATTACH_TEST_LOGS` | `failed` | Attach per-test runtime logs to Allure for `failed`, `always`, or `never` |

See `sop/logging.md` for the logging workflow and failure triage order.

Manual Appium startup is still supported:

```bash
appium
```

## Run Tests

Run the suite:

```bash
pytest
```

Run the suite through the tests entry point:

```bash
python tests/run_all.py
```

Run the first transaction scenario:

```bash
pytest "tests/transactions/test_transactions.py::TestTransactions::test_add_a_valid_expense_transaction" -vv
```

Allure result files are written to:

```text
reports/allure-results
```

Generate or serve the Allure report with the Allure CLI:

```bash
allure serve reports/allure-results
```

When tests fail, Allure includes screenshots, page source, and the per-test runtime log according
to `TRACKIFY_ATTACH_TEST_LOGS`.

Generate an optional standalone pytest-html report:

```bash
pytest --html=reports/report.html --self-contained-html
```

## BDD Code Generation

BDD scenarios can be maintained in:

```text
data/scenarios/
```

Generate pytest skeletons:

```bash
python scripts/generate_from_bdd.py
```

Generate from a single feature:

```bash
python scripts/generate_from_bdd.py --input data/scenarios/transactions.feature
```

Overwrite existing generated TODO scaffold files:

```bash
python scripts/generate_from_bdd.py --overwrite
```

Force replacement of an implemented test file:

```bash
python scripts/generate_from_bdd.py --force
```

Preview without writing files:

```bash
python scripts/generate_from_bdd.py --dry-run
```

## Current Status

Implemented:

- Python/Appium project skeleton
- Reusable functional packages under `lib/`
- Trackify UI locators, pages, and flows under `ui/`
- Android and iOS capabilities factory
- pytest driver fixture and failure screenshot hook
- Framework runtime logging and per-test Allure log attachments
- CSV-backed test data fixtures
- Allure metadata, steps, CSV data attachments, and failure screenshot attachments
- BDD feature files and pytest skeleton generator
- Transactions and Categories test modules

Still requires device inspection:

- Broaden stable locator coverage for category management and negative validation flows
- Confirm remaining assertions against a live Android emulator

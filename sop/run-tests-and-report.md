# Run Tests And Reports

Purpose: run the pytest suite and produce useful local reports.

Verify the local environment before a real device/emulator run:

```powershell
python lib\tools\check_environment.py
```

Collect tests without launching Appium flows:

```powershell
python -m pytest tests --collect-only -q
```

Run the full suite:

```powershell
python -m pytest
```

Run one test module:

```powershell
python -m pytest tests\transactions\test_transactions.py
```

Run one parametrized test:

```powershell
python -m pytest "tests\categories\test_categories.py::TestCategories::test_use_a_custom_category_in_a_transaction[automation_food_expense]"
```

Allure results are written to:

```text
reports/allure-results
```

Serve the Allure report:

```powershell
allure serve reports\allure-results
```

Generate a standalone pytest-html report:

```powershell
python -m pytest --html=reports\report.html --self-contained-html
```

Failure artifacts:

- Framework runtime log: `reports/logs/framework.log`
- Per-test runtime log: Allure attachment named `test runtime log`
- Failure screenshots: `reports/screenshots/`
- Failure page source: `reports/page-source/`
- Appium auto-start log: `reports/appium-auto.log`

Useful logging variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `TRACKIFY_LOG_LEVEL` | `INFO` | Set to `DEBUG` for detailed wait/tap/swipe/page-source logs |
| `TRACKIFY_LOG_DIR` | `reports/logs` | Directory for framework logs |
| `TRACKIFY_LOG_FILE` | `framework.log` | Framework log filename |
| `TRACKIFY_ATTACH_TEST_LOGS` | `failed` | Use `always` or `never` to change Allure runtime log attachments |
| `APPIUM_LOG_PATH` | `reports/appium-auto.log` | Appium auto-start stdout/stderr log |

Use detailed framework logs when debugging flaky UI behavior:

```powershell
$env:TRACKIFY_LOG_LEVEL = 'DEBUG'
python -m pytest
```

Attach runtime logs for every test while investigating a broad failure:

```powershell
$env:TRACKIFY_ATTACH_TEST_LOGS = 'always'
python -m pytest
```

Future skill target:

- Choose the narrowest useful pytest target, run it, summarize failures, and point to report artifacts.

# Logging

Purpose: capture framework runtime behavior for local debugging and Allure
failure diagnosis.

Default artifacts:

| Artifact | Default path | Notes |
| --- | --- | --- |
| Framework runtime log | `reports/logs/framework.log` | Recreated for each pytest session |
| Appium process log | `reports/appium-auto.log` | Appended when the fixture auto-starts Appium |
| Per-test runtime log | Allure attachment named `test runtime log` | Controlled by `TRACKIFY_ATTACH_TEST_LOGS` |

Environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `TRACKIFY_LOG_LEVEL` | `INFO` | Framework logging threshold |
| `TRACKIFY_LOG_DIR` | `reports/logs` | Framework log directory, relative to repo root unless absolute |
| `TRACKIFY_LOG_FILE` | `framework.log` | Framework log filename |
| `TRACKIFY_ATTACH_TEST_LOGS` | `failed` | Allure per-test runtime log attachment mode |
| `APPIUM_LOG_PATH` | `reports/appium-auto.log` | Appium auto-start process log |

Enable detailed page and gesture logs:

```powershell
$env:TRACKIFY_LOG_LEVEL = 'DEBUG'
python -m pytest
```

Change the framework log directory:

```powershell
$env:TRACKIFY_LOG_DIR = 'reports/custom-logs'
python -m pytest
```

Change the framework log filename:

```powershell
$env:TRACKIFY_LOG_FILE = 'debug-framework.log'
python -m pytest
```

Change the Appium auto-start log path:

```powershell
$env:APPIUM_LOG_PATH = 'reports/appium-debug.log'
python -m pytest
```

Attach test runtime logs to Allure:

```powershell
$env:TRACKIFY_ATTACH_TEST_LOGS = 'always'
python -m pytest
```

Attachment modes:

- `failed`: attach runtime logs only for failed tests. This is the default.
- `always`: attach runtime logs for every test.
- `never`: do not attach runtime logs.

Log level rules:

- `DEBUG`: waits, taps, swipes, page source checks, fallback details.
- `INFO`: test lifecycle, driver creation, Appium server lifecycle, visible category scan summaries.
- `WARNING`: fallback category matches, soft failures, timeout diagnostics.
- `ERROR`: Appium startup failures, driver creation failures, unrecoverable framework errors.

Failure triage:

1. Open the Allure `test runtime log` attachment for the failed test.
2. Check `reports/logs/framework.log` for cross-test context.
3. Inspect `reports/screenshots/` and `reports/page-source/`.
4. Check `reports/appium-auto.log` when Appium startup, session creation, or driver commands fail.

Future skill target:

- When a test fails, summarize `test runtime log`, `framework.log`, screenshots, page source, and Appium logs in that order.

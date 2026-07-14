# Prepare Test Environment

Purpose: prepare a Windows machine to run the Trackify Android Appium pytest
suite from PowerShell, PyCharm, or a future AI skill. Covers Python virtual
environment, one-time setup, emulator/real-device preparation, Appium server,
and element inspection.

## 1. Create a Python virtual environment

A project-local venv keeps dependency versions identical across the team and
prevents conflicts with other Python projects on the same machine. This step
runs once after cloning the repository.

> **AI-assisted setup:** An AI assistant (e.g. WorkBuddy) can perform this
> entire section for you — just ask. You do not need to run these commands
> manually unless you prefer to.

### 1.1 Create the venv

From the project root:

```powershell
python -m venv .venv
```

This creates a `.venv/` directory with an isolated Python interpreter and pip.
The directory is already in `.gitignore` and will not be committed.

### 1.2 Activate the venv

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If you get an execution policy error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then retry activation.

Git Bash / WSL:

```bash
source .venv/Scripts/activate
```

After activation, your prompt shows `(.venv)` and `python` / `pip` resolve to
the venv's copies. Verify:

```powershell
where python
# Should print: ...\PENN_AI_QA_AUTOMATION\.venv\Scripts\python.exe
```

### 1.3 Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

`requirements.txt` installs:

- `Appium-Python-Client` — Appium webdriver client
- `pytest` — test runner
- `pytest-html` — standalone HTML report plugin
- `allure-pytest` — Allure report integration
- `python-dotenv` — `.env` file loader

### 1.4 Configure PyCharm (optional but recommended)

1. **File > Settings > Project > Python Interpreter**
2. Click the gear icon > **Add Interpreter > Add Local Interpreter**
3. Select **Existing** and point to `.venv\Scripts\python.exe`
4. PyCharm will use this interpreter for indexing, run configurations, and
   the integrated terminal.

### 1.5 Verify

```powershell
python lib\tools\check_environment.py
```

The "Python module checks" section should show `OK` for pytest, pytest-html,
allure-pytest, and appium. If any are still `MISSING`, ensure the venv is
activated (`where python` points to `.venv`) and rerun
`pip install -r requirements.txt`.

### 1.6 Troubleshooting

- **`python -m venv` fails:** ensure Python 3.11+ is installed
  (`python --version`). Install from https://python.org if needed.
- **Activate.ps1 execution policy error:** run
  `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` (see 1.2).
- **Wrong python after activation:** if `where python` still shows a system
  Python, the venv may be corrupted. Delete `.venv\` and recreate it.
- **pip install network timeout:** use a mirror:
  `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

## 2. One-time setup

Run the Windows user environment script (sets all default env vars):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\configure-windows-user-env.ps1
```

Restart PyCharm after running the script so the IDE can read the updated user
environment variables.

Verify the toolchain is installed and on PATH:

```powershell
python lib\tools\check_environment.py
```

The script checks Node.js, npm, adb, emulator, appium CLI, Python modules
(pytest, allure-pytest, appium client), the APK path, and Appium server
reachability. If anything reports `MISSING`, install it before proceeding.

Useful manual checks:

```powershell
adb version
emulator -list-avds
appium --version
appium driver list --installed
```

If the UiAutomator2 driver is missing:

```powershell
appium driver install uiautomator2
```

## 3. Start an Android emulator

Tests default to `ANDROID_DEVICE_NAME=Android Emulator`, so an emulator is the
quickest path to a working run.

List available AVDs:

```powershell
emulator -list-avds
```

Start an emulator (replace `Pixel_7_API_34` with your AVD name):

```powershell
emulator -avd Pixel_7_API_34
```

Keep this terminal open. The emulator window will appear; wait until the home
screen is fully loaded before running tests.

If no AVD exists yet, create one:

```powershell
# List available system images (requires Android SDK)
sdkmanager --list | Select-String "system-images;android-3[0-9];google_apis"

# Create an AVD
avdmanager create avd -n Pixel_7_API_34 -k "system-images;android-34;google_apis;arm64-v8a" -d pixel_7
```

> ARM images are slower on Intel/AMD hosts. Prefer `x86_64` system images for
> better performance: `system-images;android-34;google_apis;x86_64`.

## 4. Connect a real device (alternative to emulator)

If you prefer a physical device instead of an emulator:

1. On the phone, go to **Settings > About phone** and tap **Build number** 7
   times to enable Developer options.
2. Go to **Settings > Developer options** and enable **USB debugging**.
3. Connect the phone via USB. If prompted on the device, allow USB debugging
   from this computer.
4. Override the device name env var to match your hardware:

```powershell
$env:ANDROID_DEVICE_NAME = 'your-device-serial'
```

Use `adb devices -l` (next section) to find the serial.

## 5. Verify device connectivity

Before running tests, confirm that adb sees exactly one ready device:

```powershell
adb devices -l
```

Expected output (emulator):

```text
List of devices attached
emulator-5554          device product:sdk_gphone64_arm64 model:Pixel_7_API_34 device:emu64x
```

Expected output (real device):

```text
List of devices attached
XXXXXXXX               device product:... model:... device:...
```

If the list is empty or the device shows `offline` / `unauthorized`:

- **Empty list (emulator):** the emulator has not finished booting. Wait for
  the home screen, then retry. If it still does not appear, restart the
  emulator.
- **Empty list (real device):** check the USB cable (some cables are
  charge-only), try a different USB port, and confirm USB debugging is enabled.
- **`unauthorized`:** look for an "Allow USB debugging?" dialog on the phone
  screen and tap **Allow**.
- **`offline`:** run `adb kill-server` then `adb start-server`, then retry.

If multiple devices are connected, set `ANDROID_DEVICE_NAME` to the specific
serial so Appium targets the right one:

```powershell
$env:ANDROID_DEVICE_NAME = 'emulator-5554'
```

## 6. Appium server

The framework auto-starts an Appium server when `APPIUM_AUTO_START=1` (the
default). No manual action is needed for a normal test run — the
`ManagedAppiumServer` class in `lib/mobile/appium_server.py` handles startup,
health-check, and shutdown automatically.

Auto-start logs are written to `reports\appium-auto.log`.

### Start Appium manually (for element inspection)

When you need to inspect UI elements with Appium Inspector (e.g. to find
`content-desc`, resource IDs, or text labels for new page objects), start
Appium in a separate terminal:

```powershell
appium
```

Keep it running. By default it listens on `http://127.0.0.1:4723`.

If the framework's auto-start would conflict (port already in use), set
`APPIUM_AUTO_START=0` in that terminal session so the framework reuses your
manually-started server instead of trying to start its own:

```powershell
$env:APPIUM_AUTO_START = '0'
```

### Inspect elements with Appium Inspector

1. Download **Appium Inspector** from https://github.com/appium/appium-inspector/releases.
2. Open Appium Inspector and set the following desired capabilities:

```json
{
  "platformName": "Android",
  "appium:automationName": "UiAutomator2",
  "appium:deviceName": "Android Emulator",
  "appium:appPackage": "com.blixcode.trackify",
  "appium:appActivity": "com.blixcode.trackify.MainActivity",
  "appium:app": "<absolute-path-to-project>\\apps\\app-release.apk",
  "appium:autoGrantPermissions": true,
  "appium:noReset": false
}
```

3. If the app is already installed on the emulator and you want to inspect
   without reinstalling, remove the `appium:app` capability and add
   `appium:noReset` = `true`.
4. Click **Start Session**. Appium Inspector will launch the app on the
   emulator.
5. Use the inspector to click through screens and read element attributes:
   - **content-desc** — used by `tap_accessibility()` / `is_accessibility_visible()`
   - **resource-id** — used by ID locators
   - **text** — used by `tap_first_visible_label()` and page-source text checks
6. Copy the relevant attribute values into `ui/locators/` or page object
   constants. Verify against the real app — some labels may be truncated on
   narrow screens.

### Quick element check without Inspector

For a fast page-source dump without opening Appium Inspector:

```powershell
# Dump the current screen hierarchy to a file
adb shell uiautomator dump /sdcard/ui.xml
adb pull /sdcard/ui.xml reports\ui-dump.xml
```

Open `reports\ui-dump.xml` in a browser or editor to search for
`content-desc`, `resource-id`, and `text` attributes.

## 7. Expected defaults

| Variable | Default | Purpose |
| --- | --- | --- |
| `APPIUM_SERVER_URL` | `http://127.0.0.1:4723` | Appium server endpoint |
| `APPIUM_AUTO_START` | `1` | Framework auto-starts Appium if not reachable |
| `APPIUM_STOP_ON_EXIT` | `1` | Auto-started Appium is stopped after test session |
| `APPIUM_START_TIMEOUT_SECONDS` | `30` | Max wait for Appium to become ready |
| `APPIUM_LOG_PATH` | `<project>\reports\appium-auto.log` | Auto-start stdout/stderr log |
| `MOBILE_PLATFORM` | `Android` | Target platform |
| `ANDROID_DEVICE_NAME` | `Android Emulator` | Device name passed to Appium |
| `TRACKIFY_ANDROID_APP` | `<project>\apps\app-release.apk` | APK path |
| `TRACKIFY_USE_INSTALLED_APP` | `0` | Set `1` to skip reinstalling the APK |
| `DEFAULT_WAIT_SECONDS` | `10` | Default explicit wait timeout |
| `TRACKIFY_LOG_LEVEL` | `INFO` | Framework log level (`DEBUG` for verbose) |
| `TRACKIFY_LOG_DIR` | `reports/logs` | Framework log directory |
| `TRACKIFY_LOG_FILE` | `framework.log` | Framework log filename |
| `TRACKIFY_ATTACH_TEST_LOGS` | `failed` | When to attach runtime logs (`always`/`never`) |

## 8. Troubleshooting

**Appium connection failures:**
- If pytest cannot connect to Appium, check `reports\appium-auto.log`.
- If an Appium auto-start log is missing, check `APPIUM_LOG_PATH`.
- If Appium fails to start, verify `appium` is on PATH: `where appium`.
- If the port is already in use, kill the stale process or set
  `APPIUM_SERVER_URL` to a different port.

**Device / emulator issues:**
- If `adb devices` shows nothing, ensure the emulator has finished booting or
  the real device has USB debugging enabled (see section 5).
- If Appium reports "device not found", verify `ANDROID_DEVICE_NAME` matches
  the serial shown by `adb devices`.
- If the emulator is slow or unresponsive, enable hardware acceleration
  (Intel HAXM or AMD hypervisor) in Android Studio SDK Manager.

**APK / app issues:**
- Put `app-release.apk` under the project root `apps\` folder for the default
  team setup.
- If `TRACKIFY_ANDROID_APP` points to an old `back\apps\...` location, rerun
  `scripts\configure-windows-user-env.ps1` or update the variable.
- If the APK path is different, set `TRACKIFY_ANDROID_APP` explicitly.
- If the app is already installed and you want to skip reinstall, set
  `TRACKIFY_USE_INSTALLED_APP=1`.

**Environment variables:**
- If PyCharm cannot see variables, restart PyCharm.
- If framework logs are missing, check `TRACKIFY_LOG_DIR` and
  `TRACKIFY_LOG_FILE`.
- To debug flaky UI behavior, set `TRACKIFY_LOG_LEVEL=DEBUG` for detailed
  wait/tap/swipe/page-source logs.

**Element locator issues:**
- If a locator works in Appium Inspector but fails in tests, check for
  timing issues (increase `DEFAULT_WAIT_SECONDS`) or screen truncation
  (some labels are cut off on narrow screens — see the category carousel
  fuzzy-match logic in `ui/pages/add_transaction_page.py` for reference).
- Use `adb shell uiautomator dump` (section 6) for a quick element check
  without launching Appium Inspector.

## Future skill target

- Create the Python virtual environment and install dependencies automatically
  when `.venv/` is missing or `requirements.txt` has been updated.
- Verify Appium, adb, emulator availability, environment variables, and APK
  path before test execution.
- Detect connected devices via `adb devices` and warn if none are available.
- Offer to start an emulator automatically when no device is detected.
- Optionally launch Appium Inspector with the correct capabilities for
  element inspection.

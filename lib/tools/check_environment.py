from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_ANDROID_APP_PATH = ROOT_DIR / "apps" / "app-release.apk"


COMMANDS = [
    ("node", "Node.js runtime"),
    ("npm", "Node package manager"),
    ("adb", "Android platform tools"),
    ("emulator", "Android emulator"),
    ("appium", "Appium server"),
]

PYTHON_MODULES = [
    ("pytest", "pytest"),
    ("pytest_html", "pytest-html"),
    ("allure", "allure-pytest"),
    ("appium", "Appium Python Client"),
]


def status_line(ok: bool, name: str, detail: str) -> str:
    marker = "OK" if ok else "MISSING"
    return f"{marker:8} {name:28} {detail}"


def check_command(command: str, label: str) -> bool:
    path = shutil.which(command)
    print(status_line(path is not None, label, path or command))
    return path is not None


def check_module(module: str, label: str) -> bool:
    found = importlib.util.find_spec(module) is not None
    print(status_line(found, label, module))
    return found


def check_app_path() -> bool:
    if _env_bool("TRACKIFY_USE_INSTALLED_APP", False):
        print(status_line(True, "Trackify Android APK", "skipped because TRACKIFY_USE_INSTALLED_APP=1"))
        return True

    configured = os.getenv("TRACKIFY_ANDROID_APP")
    app_path = Path(configured).expanduser() if configured else DEFAULT_ANDROID_APP_PATH
    if not app_path.is_absolute():
        app_path = ROOT_DIR / app_path
    app_path = app_path.resolve()
    if configured and not app_path.exists() and DEFAULT_ANDROID_APP_PATH.exists():
        print(status_line(True, "Trackify Android APK", str(DEFAULT_ANDROID_APP_PATH.resolve())))
        print(f"         {'':28} Ignoring stale TRACKIFY_ANDROID_APP: {app_path}")
        return True

    exists = app_path.exists()
    print(status_line(exists, "Trackify Android APK", str(app_path)))
    if not exists:
        if configured:
            print(f"         {'':28} TRACKIFY_ANDROID_APP is set but the file does not exist.")
        print(f"         {'':28} Put app-release.apk under the project root apps folder:")
        print(f"         {'':28} {DEFAULT_ANDROID_APP_PATH}")
        print(f"         {'':28} Then rerun scripts\\configure-windows-user-env.ps1,")
        print(f"         {'':28} or set TRACKIFY_ANDROID_APP to the APK file path.")
    return exists


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value in (None, ""):
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _status_url(server_url: str) -> str:
    parsed = urllib.parse.urlparse(server_url)
    path = parsed.path.rstrip("/")
    status_path = f"{path}/status" if path else "/status"
    return urllib.parse.urlunparse(parsed._replace(path=status_path, params="", query="", fragment=""))


def check_appium_server_mode() -> bool:
    server_url = os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723")
    try:
        with urllib.request.urlopen(_status_url(server_url), timeout=1.5) as response:
            reachable = 200 <= response.status < 500
    except (OSError, urllib.error.URLError):
        reachable = False

    if reachable:
        print(status_line(True, "Appium server", f"reachable at {server_url}"))
        return True

    auto_start = _env_bool("APPIUM_AUTO_START", True)
    appium_cli = shutil.which("appium")
    if auto_start and appium_cli:
        print(status_line(True, "Appium server", f"auto-start enabled via {appium_cli}"))
        return True

    detail = "not reachable; start appium or set APPIUM_AUTO_START=1"
    print(status_line(False, "Appium server", detail))
    return False


def check_connected_devices() -> bool:
    """Check if at least one Android device or emulator is connected via adb."""
    adb = shutil.which("adb")
    if adb is None:
        print(status_line(False, "Connected devices", "adb not found on PATH"))
        return False

    try:
        result = subprocess.run(
            [adb, "devices"],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        print(status_line(False, "Connected devices", "adb devices timed out"))
        return False

    ready: list[str] = []
    for line in result.stdout.splitlines()[1:]:  # skip "List of devices attached"
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            ready.append(parts[0])

    if ready:
        detail = ", ".join(ready) if len(ready) <= 3 else f"{len(ready)} devices: {', '.join(ready[:3])} ..."
        print(status_line(True, "Connected devices", detail))
        if len(ready) > 1:
            print(f"         {'':28} Multiple devices detected — set ANDROID_DEVICE_NAME to target one.")
        return True

    print(status_line(False, "Connected devices", "none — start an emulator or connect a real device"))
    print("         Hint: emulator -list-avds  then  emulator -avd <name>")
    return False


def main() -> int:
    print("Command checks")
    print(status_line(True, "Current Python runtime", sys.executable))
    command_results = [check_command(command, label) for command, label in COMMANDS]

    print("")
    print("Python module checks")
    module_results = [check_module(module, label) for module, label in PYTHON_MODULES]

    print("")
    print("App artifact checks")
    app_result = check_app_path()

    print("")
    print("Runtime mode checks")
    appium_server_result = check_appium_server_mode()

    print("")
    print("Device checks")
    device_result = check_connected_devices()

    all_ok = all(command_results) and all(module_results) and app_result and appium_server_result
    print("")
    if all_ok:
        if not device_result:
            print("Toolchain is ready, but no device is connected.")
            print("Start an emulator or connect a real device before running tests.")
            print("See: sop\\prepare-test-env.md")
            return 1
        print("Environment is ready for Appium test execution.")
        return 0

    print("Environment is not ready yet. Install missing items, then rerun this script.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

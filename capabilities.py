from __future__ import annotations

import os
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_ANDROID_APP_PATH = ROOT_DIR / "apps" / "app-release.apk"


def env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    return value if value not in (None, "") else default


def get_appium_server_url() -> str:
    return env("APPIUM_SERVER_URL", "http://127.0.0.1:4723") or "http://127.0.0.1:4723"


def get_android_app_path() -> str:
    configured = env("TRACKIFY_ANDROID_APP")
    app_path = Path(configured).expanduser() if configured else DEFAULT_ANDROID_APP_PATH
    if not app_path.is_absolute():
        app_path = ROOT_DIR / app_path
    app_path = app_path.resolve()
    if configured and not app_path.exists() and DEFAULT_ANDROID_APP_PATH.exists():
        return str(DEFAULT_ANDROID_APP_PATH.resolve())
    if not app_path.exists():
        source = (
            f"TRACKIFY_ANDROID_APP is set to {app_path}"
            if configured
            else f"default APK path is {app_path}"
        )
        raise FileNotFoundError(
            f"Trackify Android APK was not found: {source}. "
            f"Put app-release.apk under the current project root apps folder: {DEFAULT_ANDROID_APP_PATH}. "
            "If TRACKIFY_ANDROID_APP points to an old location, rerun "
            "scripts\\configure-windows-user-env.ps1 or update the variable to the APK file path. "
            "If the app is already installed and you want to skip reinstalling it, "
            "set TRACKIFY_USE_INSTALLED_APP=1."
        )
    return str(app_path)


def get_android_capabilities() -> dict[str, Any]:
    caps: dict[str, Any] = {
        "platformName": "Android",
        "appium:automationName": "UiAutomator2",
        "appium:deviceName": env("ANDROID_DEVICE_NAME", "Android Emulator"),
        "appium:appPackage": "com.blixcode.trackify",
        "appium:appActivity": "com.blixcode.trackify.MainActivity",
        "appium:appWaitActivity": "*",
        "appium:autoGrantPermissions": True,
        "appium:noReset": False,
        "appium:newCommandTimeout": 120,
    }

    platform_version = env("ANDROID_PLATFORM_VERSION")
    if platform_version:
        caps["appium:platformVersion"] = platform_version

    if env("TRACKIFY_USE_INSTALLED_APP", "0") != "1":
        caps["appium:app"] = get_android_app_path()

    return caps


def get_ios_capabilities() -> dict[str, Any]:
    return {
        "platformName": "iOS",
        "appium:automationName": "XCUITest",
        "appium:bundleId": "com.blixcode.trackify",
        "appium:deviceName": env("IOS_DEVICE_NAME", "iPhone Simulator"),
        "appium:platformVersion": env("IOS_PLATFORM_VERSION", "14.0"),
        "appium:noReset": False,
        "appium:newCommandTimeout": 120,
    }


def get_capabilities(platform: str | None = None) -> dict[str, Any]:
    selected = (platform or env("MOBILE_PLATFORM", "Android") or "Android").lower()
    if selected == "android":
        return get_android_capabilities()
    if selected == "ios":
        return get_ios_capabilities()
    raise ValueError(f"Unsupported mobile platform: {platform}")

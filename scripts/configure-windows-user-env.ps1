param(
    [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
)

$variables = [ordered]@{
    APPIUM_SERVER_URL = 'http://127.0.0.1:4723'
    APPIUM_AUTO_START = '1'
    APPIUM_STOP_ON_EXIT = '1'
    APPIUM_START_TIMEOUT_SECONDS = '30'
    APPIUM_LOG_PATH = (Join-Path $ProjectRoot 'reports\appium-auto.log')
    MOBILE_PLATFORM = 'Android'
    ANDROID_DEVICE_NAME = 'Android Emulator'
    TRACKIFY_ANDROID_APP = (Join-Path $ProjectRoot 'apps\app-release.apk')
    TRACKIFY_USE_INSTALLED_APP = '0'
    DEFAULT_WAIT_SECONDS = '10'
    TRACKIFY_LOG_LEVEL = 'INFO'
    TRACKIFY_LOG_DIR = (Join-Path $ProjectRoot 'reports\logs')
    TRACKIFY_LOG_FILE = 'framework.log'
    TRACKIFY_ATTACH_TEST_LOGS = 'failed'
}

foreach ($entry in $variables.GetEnumerator()) {
    [Environment]::SetEnvironmentVariable($entry.Key, $entry.Value, 'User')
    Write-Host ("{0}={1}" -f $entry.Key, $entry.Value)
}

Write-Host ''
Write-Host 'User environment variables were updated.'
Write-Host 'Restart PyCharm before running tests so the IDE can read the new values.'

foreach ($command in @('appium', 'adb')) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        Write-Warning "$command was not found on PATH. PyCharm auto-run may fail until PATH is fixed."
    }
}

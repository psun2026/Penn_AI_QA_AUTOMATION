from __future__ import annotations

import logging
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)


def _env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    return value if value not in (None, "") else default


def _env_bool(name: str, default: bool) -> bool:
    value = _env(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _env_int(name: str, default: int) -> int:
    value = _env(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _status_url(server_url: str) -> str:
    parsed = urllib.parse.urlparse(server_url)
    path = parsed.path.rstrip("/")
    status_path = f"{path}/status" if path else "/status"
    return urllib.parse.urlunparse(parsed._replace(path=status_path, params="", query="", fragment=""))


def is_appium_server_reachable(server_url: str, timeout: float = 1.5) -> bool:
    try:
        with urllib.request.urlopen(_status_url(server_url), timeout=timeout) as response:
            reachable = 200 <= response.status < 500
            logger.debug(
                "Appium status check: url=%s status=%s reachable=%s",
                server_url,
                response.status,
                reachable,
            )
            return reachable
    except (OSError, urllib.error.URLError) as exc:
        logger.debug("Appium status check failed: url=%s error=%s", server_url, exc)
        return False


class ManagedAppiumServer:
    def __init__(self, server_url: str):
        self.server_url = server_url
        self.process: subprocess.Popen | None = None
        self._log_file = None
        self.log_path = Path(_env("APPIUM_LOG_PATH", str(ROOT_DIR / "reports" / "appium-auto.log"))).resolve()

    def ensure_running(self) -> None:
        if is_appium_server_reachable(self.server_url):
            logger.info("Appium server is already reachable: %s", self.server_url)
            return

        if not _env_bool("APPIUM_AUTO_START", True):
            logger.error("Appium server is not reachable and auto-start is disabled: %s", self.server_url)
            raise RuntimeError(
                f"Appium server is not reachable at {self.server_url}. "
                "Start Appium manually, or set APPIUM_AUTO_START=1."
            )

        self._start()
        self._wait_until_ready()

    def stop(self) -> None:
        if self.process is None:
            if self._log_file is not None:
                logger.debug("Closing Appium log file: %s", self.log_path)
                self._log_file.close()
                self._log_file = None
            return

        if self.process.poll() is None and not _env_bool("APPIUM_STOP_ON_EXIT", True):
            logger.info("Leaving auto-started Appium server running: %s", self.server_url)
            return

        if self.process.poll() is None:
            logger.info("Stopping auto-started Appium server: %s", self.server_url)
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Appium server did not stop in time; killing process")
                self.process.kill()

        if self._log_file is not None:
            logger.debug("Closing Appium log file: %s", self.log_path)
            self._log_file.close()
            self._log_file = None

    def _start(self) -> None:
        parsed = urllib.parse.urlparse(self.server_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 4723

        appium_command = _env("APPIUM_COMMAND", "appium") or "appium"
        executable = shutil.which(appium_command)
        if executable is None:
            configured_path = Path(appium_command)
            if configured_path.exists():
                executable = str(configured_path)
            else:
                logger.error("Cannot auto-start Appium because command was not found: %s", appium_command)
                raise RuntimeError(
                    "Cannot auto-start Appium because the 'appium' command was not found. "
                    "Install Appium with 'npm install -g appium' or set APPIUM_COMMAND."
                )

        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log_file = self.log_path.open("a", encoding="utf-8")

        command = [executable, "--address", host, "--port", str(port)]
        if parsed.path.strip("/"):
            command.extend(["--base-path", parsed.path])

        logger.info("Starting Appium server: command=%s log=%s", command, self.log_path)
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.process = subprocess.Popen(
            command,
            stdout=self._log_file,
            stderr=subprocess.STDOUT,
            creationflags=creationflags,
        )

    def _wait_until_ready(self) -> None:
        timeout_seconds = _env_int("APPIUM_START_TIMEOUT_SECONDS", 30)
        deadline = time.monotonic() + timeout_seconds

        while time.monotonic() < deadline:
            if self.process is not None and self.process.poll() is not None:
                logger.error("Appium server exited before becoming ready: log=%s", self.log_path)
                raise RuntimeError(
                    "Appium server exited before becoming ready. "
                    f"Check the log: {self.log_path}"
                )
            if is_appium_server_reachable(self.server_url):
                logger.info("Appium server is ready: %s", self.server_url)
                return
            time.sleep(0.5)

        self.stop()
        logger.error("Timed out waiting for Appium server: %s log=%s", self.server_url, self.log_path)
        raise RuntimeError(
            f"Timed out waiting for Appium server at {self.server_url}. "
            f"Check the log: {self.log_path}"
        )


def ensure_appium_server(server_url: str) -> ManagedAppiumServer:
    server = ManagedAppiumServer(server_url)
    server.ensure_running()
    return server

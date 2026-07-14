from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest


TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent


def main() -> int:
    """Run every pytest test collected under the tests/ package."""
    os.chdir(PROJECT_ROOT)
    return int(pytest.main([str(TESTS_DIR), *sys.argv[1:]]))


if __name__ == "__main__":
    raise SystemExit(main())

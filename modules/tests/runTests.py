"""Discovers and runs every test in modules/tests, logging pass/fail per test.

Usage:
    python modules/tests/runTests.py
    python -m modules.tests.runTests
"""
from __future__ import annotations

import os
import sys
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TESTS_DIR = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_ERROR = "ERROR"
STATUS_SKIP = "SKIP"

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
COLOR_CODES = {
    STATUS_PASS: "\x1b[32m",   # green
    STATUS_FAIL: "\x1b[31m",   # red
    STATUS_ERROR: "\x1b[35m",  # magenta
    STATUS_SKIP: "\x1b[33m",   # yellow
}


def _enable_windows_ansi() -> None:
    """Turns on ANSI escape processing in the Windows console, if needed."""
    if os.name != "nt":
        return
    try:
        import ctypes

        ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        STD_OUTPUT_HANDLE = -11

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING)
    except OSError:
        pass


def _supports_color(stream) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    isatty = getattr(stream, "isatty", None)
    return bool(isatty and isatty())


class LoggingTestResult(unittest.TextTestResult):
    """Prints a colored [STATUS] line for every test as it finishes running."""

    def startTest(self, test: unittest.TestCase) -> None:
        super().startTest(test)
        self._started_at = time.perf_counter()

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self._log(test, STATUS_PASS)

    def addFailure(self, test: unittest.TestCase, err) -> None:
        super().addFailure(test, err)
        self._log(test, STATUS_FAIL)

    def addError(self, test: unittest.TestCase, err) -> None:
        super().addError(test, err)
        self._log(test, STATUS_ERROR)

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        self._log(test, STATUS_SKIP, suffix=f" ({reason})")

    def _log(self, test: unittest.TestCase, status: str, suffix: str = "") -> None:
        elapsed_ms = (time.perf_counter() - getattr(self, "_started_at", time.perf_counter())) * 1000
        label = f"[{status:^5}]"
        if _supports_color(getattr(self.stream, "stream", self.stream)):
            label = f"{BOLD}{COLOR_CODES[status]}{label}{RESET}"
        self.stream.writeln(f"  {label} {test.id()} ({elapsed_ms:.1f}ms){suffix}")
        self.stream.flush()


class LoggingTestRunner(unittest.TextTestRunner):
    resultclass = LoggingTestResult


def _colorize(text: str, status: str, stream=sys.stdout) -> str:
    if not _supports_color(stream):
        return text
    return f"{BOLD}{COLOR_CODES[status]}{text}{RESET}"


def main() -> int:
    _enable_windows_ansi()

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(TESTS_DIR), pattern="test_*.py", top_level_dir=str(PROJECT_ROOT))

    if suite.countTestCases() == 0:
        print(f"No tests found under {TESTS_DIR}")
        return 1

    print("=" * 70)
    print(f"Plagued test suite - {suite.countTestCases()} tests discovered")
    print("=" * 70)

    runner = LoggingTestRunner(stream=sys.stdout, verbosity=0)
    started_at = time.perf_counter()
    result = runner.run(suite)
    elapsed = time.perf_counter() - started_at

    total = result.testsRun
    failed = len(result.failures)
    errored = len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - errored - skipped

    print("=" * 70)
    print(f"Ran {total} tests in {elapsed:.2f}s")
    print(f"  {_colorize('passed:', STATUS_PASS)}  {passed}")
    print(f"  {_colorize('failed:', STATUS_FAIL)}  {failed}")
    print(f"  {_colorize('errors:', STATUS_ERROR)}  {errored}")
    print(f"  {_colorize('skipped:', STATUS_SKIP)} {skipped}")
    print("=" * 70)
    if result.wasSuccessful():
        print("RESULT: " + _colorize("SUCCESS", STATUS_PASS))
    else:
        print("RESULT: " + _colorize("FAILURE", STATUS_FAIL))
    print("=" * 70)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

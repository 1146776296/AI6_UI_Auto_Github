"""Project paths anchored to this checkout rather than the process working directory."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TESTDATA_DIR = PROJECT_ROOT / "testdata"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"
ARTIFACTS_DIR = REPORTS_DIR / "artifacts"
FAILURE_SCREENSHOTS_DIR = ARTIFACTS_DIR / "failures"
SCREENSHOTS_DIR = ARTIFACTS_DIR / "screenshots"
ALLURE_RESULTS_DIR = REPORTS_DIR / "allure-results"
ALLURE_REPORT_DIR = REPORTS_DIR / "allure-report"


def ensure_runtime_directories() -> None:
    """Create the writable directories required by a test run."""
    for directory in (
        LOGS_DIR,
        REPORTS_DIR,
        ARTIFACTS_DIR,
        FAILURE_SCREENSHOTS_DIR,
        SCREENSHOTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)

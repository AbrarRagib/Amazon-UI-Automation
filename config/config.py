"""
Central, environment-driven configuration.

Every setting can be overridden from the shell or a local `.env` file,
which keeps secrets out of the repo and makes the suite CI-friendly.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root (silently ignored if absent, e.g. in CI)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _flag(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


class Config:
    # ----- Target application -----
    BASE_URL: str = os.getenv("BASE_URL", "https://www.amazon.com").rstrip("/")

    # ----- Browser / execution -----
    BROWSER: str = os.getenv("BROWSER", "chrome").lower()
    HEADLESS: bool = _flag("HEADLESS", "true")
    IMPLICIT_WAIT: int = int(os.getenv("IMPLICIT_WAIT", "0"))
    EXPLICIT_WAIT: int = int(os.getenv("EXPLICIT_WAIT", "20"))
    PAGE_LOAD_TIMEOUT: int = int(os.getenv("PAGE_LOAD_TIMEOUT", "45"))
    WINDOW_SIZE: str = os.getenv("WINDOW_SIZE", "1920,1080")

    # ----- Feature flags for gated flows -----
    RUN_AUTH_TESTS: bool = _flag("RUN_AUTH_TESTS")
    RUN_CHECKOUT_TESTS: bool = _flag("RUN_CHECKOUT_TESTS")
    RUN_PROFILE_TESTS: bool = _flag("RUN_PROFILE_TESTS")

    # ----- Credentials (only read when auth tests are enabled) -----
    AMAZON_EMAIL: str = os.getenv("AMAZON_EMAIL", "")
    AMAZON_PASSWORD: str = os.getenv("AMAZON_PASSWORD", "")

    # ----- Paths -----
    DATA_DIR: Path = PROJECT_ROOT / "data"
    REPORTS_DIR: Path = PROJECT_ROOT / "reports"
    SCREENSHOTS_DIR: Path = REPORTS_DIR / "screenshots"


Config.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

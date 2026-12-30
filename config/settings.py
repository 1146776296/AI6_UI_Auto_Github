"""Environment-driven settings shared by the runner and Pytest fixtures."""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Mapping
from urllib.parse import urlsplit

from common.paths import PROJECT_ROOT

SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")
LOG_LEVELS = ("TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL")


class SettingsError(ValueError):
    """Raised when an environment variable cannot be turned into a valid setting."""


@dataclass(frozen=True)
class Settings:
    browser: str = "chromium"
    headless: bool = False
    slow_mo_ms: int = 0
    default_timeout_ms: int = 10_000
    viewport_width: int = 1440
    viewport_height: int = 900
    base_url: str | None = None
    auth_storage_state: Path | None = None
    screenshot_on_failure: bool = True
    log_level: str = "INFO"


def _raw_value(env: Mapping[str, str], name: str) -> str | None:
    value = env.get(name)
    if value is None or not value.strip():
        return None
    return value.strip()


def _read_bool(env: Mapping[str, str], name: str, default: bool) -> bool:
    raw = _raw_value(env, name)
    if raw is None:
        return default
    normalized = raw.lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise SettingsError(f"{name} 必须是 true/false（也支持 1/0、yes/no、on/off），当前为 {raw!r}")


def _read_int(
    env: Mapping[str, str],
    name: str,
    default: int,
    *,
    minimum: int,
) -> int:
    raw = _raw_value(env, name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise SettingsError(f"{name} 必须是整数，当前为 {raw!r}") from exc
    if value < minimum:
        raise SettingsError(f"{name} 不能小于 {minimum}，当前为 {value}")
    return value


def _read_choice(
    env: Mapping[str, str],
    name: str,
    default: str,
    choices: tuple[str, ...],
) -> str:
    value = _raw_value(env, name) or default
    normalized = value.lower() if name == "BROWSER" else value.upper()
    if normalized not in choices:
        allowed = ", ".join(choices)
        raise SettingsError(f"{name} 必须是以下值之一：{allowed}；当前为 {value!r}")
    return normalized


def _read_base_url(env: Mapping[str, str]) -> str | None:
    raw = _raw_value(env, "BASE_URL")
    if raw is None:
        return None
    parsed = urlsplit(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SettingsError(f"BASE_URL 必须是完整的 http(s) 地址，当前为 {raw!r}")
    return raw


def _read_optional_path(env: Mapping[str, str], name: str) -> Path | None:
    raw = _raw_value(env, name)
    if raw is None:
        return None
    path = Path(raw).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Parse settings without side effects; an explicitly empty mapping is respected."""
    source = os.environ if env is None else env
    return Settings(
        browser=_read_choice(source, "BROWSER", "chromium", SUPPORTED_BROWSERS),
        headless=_read_bool(source, "HEADLESS", False),
        slow_mo_ms=_read_int(source, "SLOW_MO_MS", 0, minimum=0),
        default_timeout_ms=_read_int(source, "DEFAULT_TIMEOUT_MS", 10_000, minimum=1),
        viewport_width=_read_int(source, "VIEWPORT_WIDTH", 1440, minimum=1),
        viewport_height=_read_int(source, "VIEWPORT_HEIGHT", 900, minimum=1),
        base_url=_read_base_url(source),
        auth_storage_state=_read_optional_path(source, "AUTH_STORAGE_STATE"),
        screenshot_on_failure=_read_bool(source, "SCREENSHOT_ON_FAILURE", True),
        log_level=_read_choice(source, "LOG_LEVEL", "INFO", LOG_LEVELS),
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the settings for this process, parsed on first use."""
    return load_settings()

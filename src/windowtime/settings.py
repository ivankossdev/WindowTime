"""Persistent user preferences stored as JSON."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

APP_NAME = "WindowTime"
CONFIG_FILENAME = "config.json"
DEFAULT_FONT_SIZE = 72
MIN_FONT_SIZE = 24
MAX_FONT_SIZE = 160


def clamp_font_size(value: int) -> int:
    """Clamp a font size to the supported range."""
    return max(MIN_FONT_SIZE, min(MAX_FONT_SIZE, value))


@dataclass(frozen=True)
class Settings:
    """User-facing preferences."""

    always_on_top: bool = False
    use_24h: bool = True
    font_size: int = DEFAULT_FONT_SIZE

    def __post_init__(self) -> None:
        object.__setattr__(self, "font_size", clamp_font_size(self.font_size))


def _bool_or(value: object, default: bool) -> bool:
    return value if isinstance(value, bool) else default


def _font_size_or(value: object, default: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        return default
    return clamp_font_size(value)


def _config_root(platform: str) -> Path:
    if platform == "win32":
        appdata = os.environ.get("APPDATA")
        return Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
    if platform == "darwin":
        return Path.home() / "Library" / "Application Support"
    xdg_config_home = os.environ.get("XDG_CONFIG_HOME")
    return Path(xdg_config_home) if xdg_config_home else Path.home() / ".config"


def config_path() -> Path:
    """Return the platform-specific path of the settings file."""
    return _config_root(sys.platform) / APP_NAME / CONFIG_FILENAME


def load_settings(path: Path | None = None) -> Settings:
    """Load settings from *path*, falling back to defaults on any problem."""
    path = path or config_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Settings()
    if not isinstance(data, dict):
        return Settings()
    return Settings(
        always_on_top=_bool_or(data.get("always_on_top"), False),
        use_24h=_bool_or(data.get("use_24h"), True),
        font_size=_font_size_or(data.get("font_size"), DEFAULT_FONT_SIZE),
    )


def save_settings(settings: Settings, path: Path | None = None) -> None:
    """Save settings to *path*. Failures are ignored: defaults still work."""
    path = path or config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(asdict(settings), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    except OSError:
        pass

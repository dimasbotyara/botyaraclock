"""Persistent application settings.

Only user-editable data is written by this module.  The configuration file is
stored in the platform's per-user configuration directory instead of beside
the source code or executable.
"""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys

try:
    from platformdirs import user_config_path
except ImportError:  # pragma: no cover - dependency is installed in normal use
    def user_config_path(appname: str) -> Path:
        """Small fallback for starting the app before dependencies are installed."""

        if sys.platform == "win32":
            base_dir = os.environ.get("LOCALAPPDATA") or (
                Path.home() / "AppData" / "Local"
            )
        elif sys.platform == "darwin":
            base_dir = Path.home() / "Library" / "Application Support"
        else:
            base_dir = os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config")
        return Path(base_dir) / appname


APP_NAME = "botyaraclock"
CONFIG_FILENAME = "config.json"


DEFAULT_CONFIG = {
    "language": "en",
    "theme": "dark",
    "time_format": "24h",
    "remember_window_size": True,
    "window_width": 1000,
    "window_height": 650,
    "minimize_to_tray": "smart",
    "visible_pages": [
        "clock",
        "binary_clock",
        "stopwatch",
        "timer",
        "pomodoro",
        "alarms",
        "world_clock",
        "info",
    ],
    "sidebar_collapsed": False,
    "first_run": True,
    "world_clock_cities": [
        {"name_en": "London", "name_ru": "Лондон", "timezone": "Europe/London"},
        {"name_en": "New York", "name_ru": "Нью-Йорк", "timezone": "America/New_York"},
        {"name_en": "Tokyo", "name_ru": "Токио", "timezone": "Asia/Tokyo"},
        {"name_en": "Moscow", "name_ru": "Москва", "timezone": "Europe/Moscow"},
        {"name_en": "Dubai", "name_ru": "Дубай", "timezone": "Asia/Dubai"},
        {"name_en": "Sydney", "name_ru": "Сидней", "timezone": "Australia/Sydney"},
    ],
    "pomodoro_work": 25,
    "pomodoro_short_break": 5,
    "pomodoro_long_break": 15,
    "pomodoro_sessions_before_long": 4,
    "alarms": [],
}


def get_config_dir() -> Path:
    """Return botyaraclock's OS-specific per-user configuration directory."""

    return Path(user_config_path(APP_NAME))


class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self._config_dir = get_config_dir()
        self._config_file = self._config_dir / CONFIG_FILENAME
        self._data = deepcopy(DEFAULT_CONFIG)
        self._load()

    @property
    def config_dir(self) -> Path:
        """Directory used for user configuration files."""

        return self._config_dir

    @property
    def config_file(self) -> Path:
        """Full path to the JSON configuration file."""

        return self._config_file

    def _load(self):
        if not self._config_file.is_file():
            return

        try:
            saved = json.loads(self._config_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        if isinstance(saved, dict):
            self._data.update(saved)

    def save(self):
        """Persist settings atomically in the OS configuration directory."""

        temporary_file = self._config_file.with_name(
            f".{self._config_file.name}.tmp"
        )
        try:
            self._config_dir.mkdir(parents=True, exist_ok=True)
            temporary_file.write_text(
                json.dumps(self._data, indent=4, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            temporary_file.replace(self._config_file)
        except (OSError, TypeError, ValueError):
            # Settings should never prevent the clock from starting, for
            # example when the config directory is read-only.
            try:
                temporary_file.unlink(missing_ok=True)
            except OSError:
                pass

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value

    def reset(self):
        self._data = deepcopy(DEFAULT_CONFIG)
        self._data["first_run"] = False
        self.save()

    @property
    def language(self):
        return self._data.get("language", "en")

    @language.setter
    def language(self, value):
        self._data["language"] = value

    @property
    def theme(self):
        return self._data.get("theme", "dark")

    @theme.setter
    def theme(self, value):
        self._data["theme"] = value

    @property
    def time_format(self):
        return self._data.get("time_format", "24h")

    @time_format.setter
    def time_format(self, value):
        self._data["time_format"] = value

    @property
    def first_run(self):
        return self._data.get("first_run", True)

    @first_run.setter
    def first_run(self, value):
        self._data["first_run"] = value

    @property
    def visible_pages(self):
        return self._data.get("visible_pages", DEFAULT_CONFIG["visible_pages"])

    @visible_pages.setter
    def visible_pages(self, value):
        self._data["visible_pages"] = value

    @property
    def sidebar_collapsed(self):
        return self._data.get("sidebar_collapsed", False)

    @sidebar_collapsed.setter
    def sidebar_collapsed(self, value):
        self._data["sidebar_collapsed"] = value

    @property
    def remember_window_size(self):
        return self._data.get("remember_window_size", True)

    @property
    def window_width(self):
        return self._data.get("window_width", 1000)

    @window_width.setter
    def window_width(self, value):
        self._data["window_width"] = value

    @property
    def window_height(self):
        return self._data.get("window_height", 650)

    @window_height.setter
    def window_height(self, value):
        self._data["window_height"] = value

    @property
    def minimize_to_tray(self):
        return self._data.get("minimize_to_tray", "smart")

    @minimize_to_tray.setter
    def minimize_to_tray(self, value):
        self._data["minimize_to_tray"] = value

    @property
    def world_clock_cities(self):
        return self._data.get("world_clock_cities", DEFAULT_CONFIG["world_clock_cities"])

    @world_clock_cities.setter
    def world_clock_cities(self, value):
        self._data["world_clock_cities"] = value

    @property
    def alarms(self):
        return self._data.get("alarms", [])

    @alarms.setter
    def alarms(self, value):
        self._data["alarms"] = value

    @property
    def pomodoro_work(self):
        return self._data.get("pomodoro_work", 25)

    @property
    def pomodoro_short_break(self):
        return self._data.get("pomodoro_short_break", 5)

    @property
    def pomodoro_long_break(self):
        return self._data.get("pomodoro_long_break", 15)

    @property
    def pomodoro_sessions_before_long(self):
        return self._data.get("pomodoro_sessions_before_long", 4)

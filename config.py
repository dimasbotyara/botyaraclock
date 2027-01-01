"""Persistent application settings.

Only user-editable data is written by this module.  The configuration file is
stored in the platform's per-user configuration directory instead of beside
the source code or executable.

Loaded data is validated and sanitized: a hand-edited or corrupted
``config.json`` (wrong types, out-of-range values, invalid UTF-8, ...)
must never prevent the application from starting.
"""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import uuid

try:
    import pytz
except ImportError:  # pragma: no cover - pytz is a runtime dependency
    pytz = None

from time_utils import parse_hhmm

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

from themes import THEMES


APP_NAME = "botyaraclock"
CONFIG_FILENAME = "config.json"

#: Canonical order of all application pages.  ``widgets.sidebar`` and the
#: setup wizard / settings page derive their page lists from this single
#: definition so the order cannot drift between modules.
PAGE_ORDER = [
    "clock",
    "binary_clock",
    "stopwatch",
    "timer",
    "pomodoro",
    "alarms",
    "world_clock",
    "info",
    "settings",
]

_KNOWN_PAGES = frozenset(PAGE_ORDER)
_LANGUAGES = frozenset({"en", "ru"})
_TIME_FORMATS = frozenset({"24h", "12h"})
_TRAY_MODES = frozenset({"smart", "always", "never"})
_REPEAT_MODES = frozenset({"once", "daily", "weekdays", "weekends", "custom"})
_DAY_KEYS = frozenset(
    {
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday",
    }
)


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


def _sanitized_int(value: object, default: int, minimum: int, maximum: int) -> int:
    """Return ``value`` as an int clamped to the range, or ``default``."""

    if isinstance(value, bool):
        return default
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if not isinstance(value, int):
        return default
    return max(minimum, min(maximum, value))


def _sanitize_alarms(raw: object) -> list:
    """Keep only well-formed alarm entries, normalized to ``HH:MM``."""

    if not isinstance(raw, list):
        return []
    cleaned = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        parsed_time = parse_hhmm(entry.get("time"))
        if parsed_time is None:
            continue
        hour, minute = parsed_time
        alarm_id = entry.get("id")
        if not isinstance(alarm_id, str) or not alarm_id:
            alarm_id = str(uuid.uuid4())
        repeat = entry.get("repeat")
        if not isinstance(repeat, str) or repeat not in _REPEAT_MODES:
            repeat = "once"
        raw_days = entry.get("custom_days")
        custom_days = (
            [
                day
                for day in raw_days
                if isinstance(day, str) and day in _DAY_KEYS
            ]
            if isinstance(raw_days, list)
            else []
        )
        label = entry.get("label")
        if not isinstance(label, str):
            label = ""
        enabled = entry.get("enabled", True)
        if not isinstance(enabled, bool):
            enabled = True
        cleaned.append(
            {
                "id": alarm_id,
                "time": f"{hour:02d}:{minute:02d}",
                "label": label,
                "repeat": repeat,
                "custom_days": custom_days,
                "enabled": enabled,
            }
        )
    return cleaned


def _sanitize_world_clock_cities(raw: object) -> list:
    """Keep only well-formed city entries with a valid timezone."""

    if not isinstance(raw, list):
        return deepcopy(DEFAULT_CONFIG["world_clock_cities"])
    cleaned = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        timezone_name = entry.get("timezone")
        if not isinstance(timezone_name, str) or not timezone_name.strip():
            continue
        timezone_name = timezone_name.strip()
        if pytz is not None:
            try:
                pytz.timezone(timezone_name)
            except Exception:
                continue
        fallback_name = timezone_name.split("/")[-1].replace("_", " ")
        name_en = entry.get("name_en")
        if not isinstance(name_en, str) or not name_en:
            name_en = fallback_name
        name_ru = entry.get("name_ru")
        if not isinstance(name_ru, str) or not name_ru:
            name_ru = fallback_name
        cleaned.append(
            {
                "name_en": name_en,
                "name_ru": name_ru,
                "timezone": timezone_name,
            }
        )
    return cleaned


def _sanitize_config(data: dict) -> dict:
    """Replace invalid values in ``data`` with safe defaults, in place."""

    # NOTE: membership tests on JSONLoaded values must check ``str`` first --
    # ``["x"] in some_set`` raises TypeError for unhashable values.
    if not isinstance(data.get("language"), str) or data["language"] not in _LANGUAGES:
        data["language"] = DEFAULT_CONFIG["language"]
    if not isinstance(data.get("theme"), str) or data["theme"] not in THEMES:
        data["theme"] = DEFAULT_CONFIG["theme"]
    if (
        not isinstance(data.get("time_format"), str)
        or data["time_format"] not in _TIME_FORMATS
    ):
        data["time_format"] = DEFAULT_CONFIG["time_format"]
    if (
        not isinstance(data.get("minimize_to_tray"), str)
        or data["minimize_to_tray"] not in _TRAY_MODES
    ):
        data["minimize_to_tray"] = DEFAULT_CONFIG["minimize_to_tray"]

    for key in ("remember_window_size", "sidebar_collapsed", "first_run"):
        if not isinstance(data.get(key), bool):
            data[key] = DEFAULT_CONFIG[key]

    data["window_width"] = _sanitized_int(
        data.get("window_width"), DEFAULT_CONFIG["window_width"], 100, 16384
    )
    data["window_height"] = _sanitized_int(
        data.get("window_height"), DEFAULT_CONFIG["window_height"], 100, 16384
    )

    # Visible pages: keep known pages in canonical order; an empty result
    # would leave the sidebar with no page buttons at all, so fall back.
    raw_pages = data.get("visible_pages")
    cleaned_pages = []
    if isinstance(raw_pages, list):
        for page in raw_pages:
            if (
                isinstance(page, str)
                and page in _KNOWN_PAGES
                and page not in cleaned_pages
            ):
                cleaned_pages.append(page)
    data["visible_pages"] = (
        cleaned_pages if cleaned_pages else list(DEFAULT_CONFIG["visible_pages"])
    )

    data["alarms"] = _sanitize_alarms(data.get("alarms"))
    data["world_clock_cities"] = _sanitize_world_clock_cities(
        data.get("world_clock_cities")
    )

    data["pomodoro_work"] = _sanitized_int(
        data.get("pomodoro_work"), DEFAULT_CONFIG["pomodoro_work"], 1, 600
    )
    data["pomodoro_short_break"] = _sanitized_int(
        data.get("pomodoro_short_break"),
        DEFAULT_CONFIG["pomodoro_short_break"],
        1,
        600,
    )
    data["pomodoro_long_break"] = _sanitized_int(
        data.get("pomodoro_long_break"), DEFAULT_CONFIG["pomodoro_long_break"], 1, 600
    )
    data["pomodoro_sessions_before_long"] = _sanitized_int(
        data.get("pomodoro_sessions_before_long"),
        DEFAULT_CONFIG["pomodoro_sessions_before_long"],
        1,
        100,
    )
    return data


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
        except (OSError, ValueError):
            # ValueError covers both json.JSONDecodeError and
            # UnicodeDecodeError (invalid UTF-8 in a corrupted file).
            return

        if isinstance(saved, dict):
            self._data.update(saved)
            _sanitize_config(self._data)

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
        # Return a copy so callers cannot mutate our internal list (or the
        # shared DEFAULT_CONFIG list) without going through the setter.
        return list(self._data.get("visible_pages", DEFAULT_CONFIG["visible_pages"]))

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

    @remember_window_size.setter
    def remember_window_size(self, value):
        self._data["remember_window_size"] = value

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
        # Copy the list and its dicts: callers may freely mutate the result
        # and assign it back through the setter without affecting us or
        # DEFAULT_CONFIG in the meantime.
        return [
            dict(city) if isinstance(city, dict) else city
            for city in self._data.get(
                "world_clock_cities", DEFAULT_CONFIG["world_clock_cities"]
            )
        ]

    @world_clock_cities.setter
    def world_clock_cities(self, value):
        self._data["world_clock_cities"] = value

    @property
    def alarms(self):
        # NOTE: only the list is copied, the alarm dicts are shared on
        # purpose.  The alarms page flips ``enabled`` on a dict and then
        # saves; that must keep working.
        return list(self._data.get("alarms", []))

    @alarms.setter
    def alarms(self, value):
        self._data["alarms"] = value

    @property
    def pomodoro_work(self):
        return self._data.get("pomodoro_work", 25)

    @pomodoro_work.setter
    def pomodoro_work(self, value):
        self._data["pomodoro_work"] = value

    @property
    def pomodoro_short_break(self):
        return self._data.get("pomodoro_short_break", 5)

    @pomodoro_short_break.setter
    def pomodoro_short_break(self, value):
        self._data["pomodoro_short_break"] = value

    @property
    def pomodoro_long_break(self):
        return self._data.get("pomodoro_long_break", 15)

    @pomodoro_long_break.setter
    def pomodoro_long_break(self, value):
        self._data["pomodoro_long_break"] = value

    @property
    def pomodoro_sessions_before_long(self):
        return self._data.get("pomodoro_sessions_before_long", 4)

    @pomodoro_sessions_before_long.setter
    def pomodoro_sessions_before_long(self, value):
        self._data["pomodoro_sessions_before_long"] = value

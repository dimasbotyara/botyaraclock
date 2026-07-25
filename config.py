import json
import os
from pathlib import Path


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

        self._config_dir = Path(os.path.expanduser("~")) / ".config" / "botyaraclock"
        self._config_file = self._config_dir / "config.json"
        self._data = dict(DEFAULT_CONFIG)
        self._load()

    def _load(self):
        if self._config_file.exists():
            try:
                with open(self._config_file, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                for key, value in saved.items():
                    self._data[key] = value
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        self._config_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self._config_file, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=4, ensure_ascii=False)
        except IOError:
            pass

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value

    def reset(self):
        self._data = dict(DEFAULT_CONFIG)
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

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config import APP_NAME, Config, DEFAULT_CONFIG, get_config_dir
from paths import application_root, resource_path


class ResourcePathTests(unittest.TestCase):
    def test_resources_are_resolved_relative_to_the_application(self):
        root = application_root()
        font = resource_path("fonts", "JetBrainsMonoNerdFont-Regular.ttf")

        self.assertEqual(root, Path(__file__).resolve().parents[1])
        self.assertTrue(font.is_file())
        self.assertTrue(font.is_relative_to(root))


class ConfigTests(unittest.TestCase):
    def test_application_name_is_lowercase(self):
        self.assertEqual(APP_NAME, APP_NAME.lower())

    def setUp(self):
        self._old_instance = Config._instance
        Config._instance = None
        self._temp_dir = tempfile.TemporaryDirectory()
        self._config_dir = Path(self._temp_dir.name) / "os-config"
        self._config_path_patch = patch(
            "config.user_config_path", return_value=self._config_dir
        )
        self._config_path_patch.start()

    def tearDown(self):
        self._config_path_patch.stop()
        Config._instance = self._old_instance
        self._temp_dir.cleanup()

    def test_config_directory_comes_from_platformdirs(self):
        self.assertEqual(get_config_dir(), self._config_dir)
        self.assertNotEqual(get_config_dir(), Path.cwd())

    def test_config_is_saved_outside_the_project_and_loaded_again(self):
        settings = Config()
        settings.language = "ru"
        settings.save()

        self.assertEqual(settings.config_file, self._config_dir / "config.json")
        self.assertTrue(settings.config_file.is_file())
        self.assertNotEqual(settings.config_file.parent, Path.cwd())

        Config._instance = None
        loaded = Config()
        self.assertEqual(loaded.language, "ru")

    def test_default_nested_values_are_not_shared_between_instances(self):
        settings = Config()
        settings.alarms.append({"time": "12:00"})

        self.assertEqual(DEFAULT_CONFIG["alarms"], [])


class ConfigValidationTests(unittest.TestCase):
    """A corrupted config.json must never crash startup."""

    def setUp(self):
        self._old_instance = Config._instance
        Config._instance = None
        self._temp_dir = tempfile.TemporaryDirectory()
        self._config_dir = Path(self._temp_dir.name) / "os-config"
        self._config_path_patch = patch(
            "config.user_config_path", return_value=self._config_dir
        )
        self._config_path_patch.start()

    def tearDown(self):
        self._config_path_patch.stop()
        Config._instance = None
        self._temp_dir.cleanup()
        Config._instance = self._old_instance

    def _write_config(self, data):
        self._config_dir.mkdir(parents=True, exist_ok=True)
        config_file = self._config_dir / "config.json"
        if isinstance(data, bytes):
            config_file.write_bytes(data)
        else:
            config_file.write_text(json.dumps(data), encoding="utf-8")

    def _load(self, data) -> Config:
        self._write_config(data)
        Config._instance = None
        return Config()

    def test_invalid_utf8_config_falls_back_to_defaults(self):
        loaded = self._load(b"\xff\xfe not utf-8")
        self.assertEqual(loaded.language, "en")
        self.assertEqual(loaded.theme, "dark")

    def test_not_an_object_config_falls_back_to_defaults(self):
        loaded = self._load([1, 2, 3])
        self.assertEqual(loaded.language, "en")

    def test_corrupt_value_types_are_sanitized(self):
        loaded = self._load(
            {
                "language": 123,
                "theme": ["x"],
                "time_format": "25h",
                "minimize_to_tray": 42,
                "remember_window_size": "yes",
                "window_width": "wide",
                "window_height": -5,
                "sidebar_collapsed": [],
                "pomodoro_work": 0,
                "pomodoro_short_break": "abc",
                "pomodoro_sessions_before_long": 0,
            }
        )
        self.assertEqual(loaded.language, "en")
        self.assertEqual(loaded.theme, "dark")
        self.assertEqual(loaded.time_format, "24h")
        self.assertEqual(loaded.minimize_to_tray, "smart")
        self.assertTrue(loaded.remember_window_size)
        self.assertEqual(loaded.window_width, 1000)
        self.assertEqual(loaded.window_height, 100)  # clamped to minimum
        self.assertFalse(loaded.sidebar_collapsed)
        self.assertEqual(loaded.pomodoro_work, 1)  # clamped to minimum
        self.assertEqual(loaded.pomodoro_short_break, 5)
        self.assertEqual(loaded.pomodoro_sessions_before_long, 1)

    def test_visible_pages_are_filtered(self):
        loaded = self._load(
            {"visible_pages": ["timer", "bogus", "clock", "timer", 123, ["x"]]}
        )
        self.assertEqual(loaded.visible_pages, ["timer", "clock"])

    def test_visible_pages_fall_back_to_defaults_when_unusable(self):
        loaded = self._load({"visible_pages": "clock"})
        self.assertEqual(
            loaded.visible_pages, DEFAULT_CONFIG["visible_pages"]
        )
        self.assertNotEqual(loaded.visible_pages, [])

    def test_alarms_are_sanitized(self):
        loaded = self._load(
            {
                "alarms": [
                    {
                        "id": "a",
                        "time": "8:05",
                        "label": "Wake",
                        "repeat": "daily",
                        "custom_days": ["monday", "funday"],
                        "enabled": False,
                    },
                    {"time": "99:99"},
                    "junk",
                    {"time": "07:30", "repeat": "weird", "custom_days": {}},
                ]
            }
        )
        alarms = loaded.alarms
        self.assertEqual(len(alarms), 2)
        self.assertEqual(alarms[0]["time"], "08:05")  # normalized
        self.assertFalse(alarms[0]["enabled"])
        self.assertEqual(alarms[0]["custom_days"], ["monday"])
        self.assertEqual(alarms[1]["repeat"], "once")
        self.assertEqual(alarms[1]["custom_days"], [])
        self.assertTrue(alarms[1]["id"])  # generated

    def test_world_clock_cities_are_sanitized(self):
        loaded = self._load(
            {
                "world_clock_cities": [
                    {"timezone": "Europe/Paris"},
                    {"timezone": "Bogus/Zone"},
                    {"name_en": "No timezone"},
                    "junk",
                ]
            }
        )
        cities = loaded.world_clock_cities
        self.assertEqual(len(cities), 1)
        self.assertEqual(cities[0]["timezone"], "Europe/Paris")
        self.assertEqual(cities[0]["name_en"], "Paris")  # name filled in

    def test_list_getters_return_copies(self):
        loaded = self._load({})
        pages = loaded.visible_pages
        pages.clear()
        self.assertEqual(loaded.visible_pages, DEFAULT_CONFIG["visible_pages"])
        loaded.alarms.append({"time": "12:00"})
        self.assertEqual(loaded.alarms, [])
        cities = loaded.world_clock_cities
        cities.append({"timezone": "Europe/Paris"})
        self.assertEqual(
            len(loaded.world_clock_cities),
            len(DEFAULT_CONFIG["world_clock_cities"]),
        )
        self.assertEqual(
            len(DEFAULT_CONFIG["visible_pages"]), 8
        )

    def test_new_property_setters(self):
        loaded = self._load({})
        loaded.remember_window_size = False
        self.assertFalse(loaded.remember_window_size)
        loaded.pomodoro_work = 30
        self.assertEqual(loaded.pomodoro_work, 30)
        loaded.pomodoro_sessions_before_long = 2
        self.assertEqual(loaded.pomodoro_sessions_before_long, 2)


if __name__ == "__main__":
    unittest.main()

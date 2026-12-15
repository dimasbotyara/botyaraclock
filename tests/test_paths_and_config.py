import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import config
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


if __name__ == "__main__":
    unittest.main()

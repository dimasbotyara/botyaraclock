import unittest
from datetime import datetime, timedelta

from i18n import TRANSLATIONS
from themes import THEMES, build_stylesheet
from time_utils import (
    duration_seconds,
    format_hms,
    format_utc_offset,
    milliseconds_until_next_second,
    parse_hhmm,
    total_iso_weeks,
)


class FormatUtcOffsetTests(unittest.TestCase):
    def test_positive_offsets(self):
        self.assertEqual(
            format_utc_offset(timedelta(hours=5, minutes=30)), "UTC+5:30"
        )
        self.assertEqual(
            format_utc_offset(timedelta(hours=5, minutes=45)), "UTC+5:45"
        )
        self.assertEqual(format_utc_offset(timedelta(hours=14)), "UTC+14")

    def test_negative_offsets_use_absolute_value(self):
        # Regression test: floor division used to render -3:30 as UTC-4:30.
        self.assertEqual(
            format_utc_offset(timedelta(hours=-3, minutes=-30)), "UTC-3:30"
        )
        self.assertEqual(
            format_utc_offset(timedelta(hours=-4, minutes=-30)), "UTC-4:30"
        )
        self.assertEqual(
            format_utc_offset(timedelta(minutes=-30)), "UTC-0:30"
        )
        self.assertEqual(format_utc_offset(timedelta(hours=-5)), "UTC-5")

    def test_zero_and_none(self):
        self.assertEqual(format_utc_offset(timedelta(0)), "UTC+0")
        self.assertEqual(format_utc_offset(None), "")


class ParseHhmmTests(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(parse_hhmm("08:30"), (8, 30))
        self.assertEqual(parse_hhmm("8:05"), (8, 5))
        self.assertEqual(parse_hhmm(" 23:59 "), (23, 59))
        self.assertEqual(parse_hhmm("00:00"), (0, 0))

    def test_invalid_values_return_none(self):
        for value in ("24:00", "12:60", "ab:cd", "8", "", "08:30:00", None, 830, ["08:30"]):
            self.assertIsNone(parse_hhmm(value), value)


class TotalIsoWeeksTests(unittest.TestCase):
    def test_known_years(self):
        self.assertEqual(total_iso_weeks(2020), 53)
        self.assertEqual(total_iso_weeks(2026), 53)
        self.assertEqual(total_iso_weeks(2021), 52)
        self.assertEqual(total_iso_weeks(2027), 52)


class DurationSecondsTests(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(duration_seconds("1", "30", "15"), 5415)
        self.assertEqual(duration_seconds(1, 2, 3), 3723)
        self.assertEqual(duration_seconds("", None, "45"), 45)
        self.assertEqual(duration_seconds(" 2 ", "0", "0"), 7200)

    def test_invalid_values_raise(self):
        with self.assertRaises(ValueError):
            duration_seconds("ab", "0", "0")
        with self.assertRaises(ValueError):
            duration_seconds("-1", "0", "0")


class FormatHmsTests(unittest.TestCase):
    def test_formatting(self):
        self.assertEqual(format_hms(0), "00:00:00")
        self.assertEqual(format_hms(5415), "01:30:15")
        self.assertEqual(format_hms(360000), "100:00:00")

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            format_hms(-1)


class MillisecondsUntilNextSecondTests(unittest.TestCase):
    def test_boundaries(self):
        base = datetime(2027, 1, 1, 12, 0, 0)
        self.assertEqual(milliseconds_until_next_second(base), 1000)
        self.assertEqual(
            milliseconds_until_next_second(
                base.replace(microsecond=250_000)
            ),
            750,
        )
        self.assertEqual(
            milliseconds_until_next_second(
                base.replace(microsecond=999_999)
            ),
            1,
        )


class I18nIntegrityTests(unittest.TestCase):
    def test_every_key_has_english_and_russian(self):
        for key, entry in TRANSLATIONS.items():
            self.assertEqual(set(entry), {"en", "ru"}, key)
            self.assertEqual(
                isinstance(entry["en"], list),
                isinstance(entry["ru"], list),
                key,
            )

    def test_keys_used_by_fixed_code_paths_exist(self):
        for key in (
            "collapse",
            "expand",
            "quit",
            "laps",
            "select_at_least_one_day",
        ):
            self.assertIn(key, TRANSLATIONS)


class ThemesIntegrityTests(unittest.TestCase):
    def test_all_themes_share_the_same_keys(self):
        reference = set(THEMES["dark"])
        for name, theme in THEMES.items():
            self.assertEqual(set(theme), reference, name)

    def test_every_theme_builds_a_stylesheet(self):
        for name in THEMES:
            stylesheet = build_stylesheet(name)
            self.assertIsInstance(stylesheet, str)
            self.assertIn("#", stylesheet)


if __name__ == "__main__":
    unittest.main()

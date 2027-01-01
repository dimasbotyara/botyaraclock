"""Regression tests for widget logic fixed during the bug hunt.

These tests need Qt; they run headless via the offscreen platform and are
skipped (not failed) when PyQt6 or its system libraries are unavailable.
"""

import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from config import Config

APP = None
QApplication = QMessageBox = QDialog = QCloseEvent = None
TimerPage = PomodoroPage = PomodoroState = None
StopwatchPage = AlarmCard = AlarmDialog = None
WorldClockCard = Sidebar = SetupWizard = BotyaraClock = InfoPage = None


def setUpModule():
    global APP, QApplication, QMessageBox, QDialog, QCloseEvent
    global TimerPage, PomodoroPage, PomodoroState
    global StopwatchPage, AlarmCard, AlarmDialog
    global WorldClockCard, Sidebar, SetupWizard, BotyaraClock, InfoPage
    try:
        from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
        from PyQt6.QtGui import QCloseEvent as _QCloseEvent

        from pages.timer import TimerPage as _TimerPage
        from pages.pomodoro import PomodoroPage as _PomodoroPage, PomodoroState as _State
        from pages.stopwatch import StopwatchPage as _StopwatchPage
        from pages.alarms import AlarmCard as _AlarmCard, AlarmDialog as _AlarmDialog
        from pages.world_clock import WorldClockCard as _WorldClockCard
        from pages.info import InfoPage as _InfoPage
        from widgets.sidebar import Sidebar as _Sidebar
        from setup_wizard import SetupWizard as _SetupWizard
        from app import BotyaraClock as _BotyaraClock
    except Exception as exc:  # ImportError or missing Qt system libraries
        raise unittest.SkipTest(f"PyQt6 unavailable in this environment: {exc}")

    QApplication = QApplication
    QMessageBox = QMessageBox
    QDialog = QDialog
    QCloseEvent = _QCloseEvent
    TimerPage = _TimerPage
    PomodoroPage = _PomodoroPage
    PomodoroState = _State
    StopwatchPage = _StopwatchPage
    AlarmCard = _AlarmCard
    AlarmDialog = _AlarmDialog
    WorldClockCard = _WorldClockCard
    InfoPage = _InfoPage
    Sidebar = _Sidebar
    SetupWizard = _SetupWizard
    BotyaraClock = _BotyaraClock

    APP = QApplication.instance() or QApplication([])


class FakeMainWindow:
    """Stand-in for BotyaraClock's timer-activity reporting."""

    def __init__(self):
        self.active_sources = set()

    def set_has_active_timer(self, active, source="timer"):
        if active:
            self.active_sources.add(source)
        else:
            self.active_sources.discard(source)


class UiLogicTests(unittest.TestCase):
    def setUp(self):
        self._old_instance = Config._instance
        Config._instance = None
        self._temp_dir = tempfile.TemporaryDirectory()
        self._config_dir = Path(self._temp_dir.name) / "os-config"
        self._patch = patch(
            "config.user_config_path", return_value=self._config_dir
        )
        self._patch.start()
        self.config = Config()
        self._widgets = []

    def tearDown(self):
        for widget in self._widgets:
            widget.close()
            widget.deleteLater()
        APP.processEvents()
        self._patch.stop()
        Config._instance = None
        self._temp_dir.cleanup()
        Config._instance = self._old_instance

    def track(self, widget):
        self._widgets.append(widget)
        return widget

    # ----- TimerPage -----

    def test_timer_non_numeric_input_does_not_crash(self):
        page = self.track(TimerPage(main_window=FakeMainWindow()))
        page.h_input.setText("ab")
        page.m_input.setText("cd")
        page.s_input.setText("ef")
        page._toggle_timer()  # used to raise ValueError
        self.assertFalse(page._running)

    def test_timer_pause_clears_active_flag(self):
        fake = FakeMainWindow()
        page = self.track(TimerPage(main_window=fake))
        page.m_input.setText("1")
        page._toggle_timer()
        self.assertEqual(fake.active_sources, {"timer"})
        page._toggle_timer()  # pause
        self.assertFalse(page._running)
        self.assertEqual(fake.active_sources, set())
        page._toggle_timer()  # resume
        self.assertEqual(fake.active_sources, {"timer"})
        page._reset_timer()
        self.assertEqual(fake.active_sources, set())

    def test_timer_finishes_immediately_at_zero(self):
        page = self.track(TimerPage(main_window=FakeMainWindow()))
        page._send_notification = lambda: None
        page._total_seconds = 60
        page._time_left = 1
        page._tick()
        self.assertEqual(page._time_left, 0)
        self.assertTrue(page._finished)
        self.assertFalse(page._running)

    def test_timer_presets_disable_while_running_and_translate(self):
        page = self.track(TimerPage(main_window=FakeMainWindow()))
        self.config.language = "ru"
        page.on_language_changed()
        texts = [btn.text() for btn, _key in page._preset_buttons]
        self.assertTrue(all("мин" in text for text in texts), texts)

        page.m_input.setText("1")
        page._toggle_timer()
        self.assertTrue(all(not btn.isEnabled() for btn, _ in page._preset_buttons))
        page._reset_timer()
        self.assertTrue(all(btn.isEnabled() for btn, _ in page._preset_buttons))

    # ----- PomodoroPage -----

    def test_pomodoro_skip_in_idle_is_noop(self):
        page = self.track(PomodoroPage())
        page._skip_phase()
        self.assertEqual(page._sessions_completed, 0)
        self.assertEqual(page._state, PomodoroState.IDLE)

    def test_pomodoro_tick_completes_phase_and_autostarts_break(self):
        page = self.track(PomodoroPage())
        page._send_notification = lambda: None
        page._state = PomodoroState.WORK
        page._total_time = 25 * 60
        page._time_left = 1
        page._tick()
        self.assertEqual(page._sessions_completed, 1)
        self.assertEqual(page._state, PomodoroState.SHORT_BREAK)
        self.assertTrue(page._running)  # auto-started next phase

    # ----- StopwatchPage -----

    def test_stopwatch_russian_laps_header(self):
        self.config.language = "ru"
        page = self.track(StopwatchPage())
        self.assertEqual(page.laps_header.text(), "Круги")

    # ----- Alarms -----

    def test_alarm_card_malformed_time_in_12h_does_not_crash(self):
        self.config.time_format = "12h"
        card = self.track(
            AlarmCard(
                {
                    "id": "1",
                    "time": "8",
                    "label": "",
                    "repeat": "once",
                    "enabled": True,
                },
                self.config,
            )
        )
        self.assertIsNotNone(card)

    def test_alarm_dialog_custom_without_days_is_rejected(self):
        dialog = self.track(AlarmDialog(self.config))
        custom_index = next(
            i
            for i in range(dialog.repeat_combo.count())
            if dialog.repeat_combo.itemData(i) == "custom"
        )
        dialog.repeat_combo.setCurrentIndex(custom_index)

        with patch.object(QMessageBox, "exec", return_value=0):
            dialog.accept()
        self.assertEqual(dialog.result(), 0)  # not accepted

        dialog.day_checkboxes["monday"].setChecked(True)
        dialog.accept()
        self.assertEqual(dialog.result(), 1)  # QDialog.Accepted

    # ----- WorldClock -----

    def test_world_clock_negative_fractional_offset(self):
        card = self.track(
            WorldClockCard(
                {
                    "name_en": "St. John's",
                    "name_ru": "Сент-Джонс",
                    "timezone": "America/St_Johns",
                },
                self.config,
            )
        )
        card.update_time()
        self.assertIn(
            card.offset_label.text(), {"UTC-3:30", "UTC-2:30"}
        )

    # ----- Sidebar -----

    def test_sidebar_spacer_exists_without_info_page(self):
        self.config.visible_pages = ["clock"]
        sidebar = self.track(Sidebar())
        spacers = [
            sidebar.main_layout.itemAt(i)
            for i in range(sidebar.main_layout.count())
        ]
        self.assertTrue(any(item.spacerItem() is not None for item in spacers))
        sidebar.rebuild()
        self.assertEqual(set(sidebar._buttons), {"clock", "settings"})

    # ----- SetupWizard -----

    def test_wizard_empty_page_selection_falls_back_to_clock(self):
        wizard = self.track(SetupWizard())
        for checkbox in wizard._page_checkboxes.values():
            checkbox.setChecked(False)
        wizard._apply_and_close()
        self.assertEqual(self.config.visible_pages, ["clock"])

    def test_wizard_language_switch_retranslates_titles(self):
        wizard = self.track(SetupWizard())
        wizard._on_lang_changed("ru", True)
        self.assertEqual(
            wizard._page_titles["setup_time_format"].text(),
            "Выберите формат времени:",
        )
        self.assertEqual(
            wizard._page_titles["setup_pages"].text(),
            "Выберите видимые вкладки:",
        )

    # ----- InfoPage calculations -----

    def test_julian_date_known_value(self):
        jd = InfoPage._calculate_julian_date(
            datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)
        )
        self.assertAlmostEqual(jd, 2451545.0, places=6)

    def test_moon_phase_known_new_and_full_moon(self):
        phase, name = InfoPage._calculate_moon_phase(
            datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
        )
        self.assertAlmostEqual(phase, 0.0, places=3)
        self.assertEqual(name, "new_moon")

        phase, name = InfoPage._calculate_moon_phase(
            datetime(2000, 1, 21, 4, 40, tzinfo=timezone.utc)
        )
        self.assertEqual(name, "full_moon")

    def test_moon_phase_same_instant_any_timezone(self):
        utc_phase, _ = InfoPage._calculate_moon_phase(
            datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
        )
        plus3 = timezone(timedelta(hours=3))
        local_phase, _ = InfoPage._calculate_moon_phase(
            datetime(2000, 1, 6, 21, 14, tzinfo=plus3)
        )
        self.assertAlmostEqual(utc_phase, local_phase, places=9)

    # ----- BotyaraClock tray/timer bookkeeping -----

    def test_app_tray_quit_and_timer_sources(self):
        window = self.track(BotyaraClock())

        window.set_has_active_timer(True, "timer")
        window.set_has_active_timer(True, "pomodoro")
        window.set_has_active_timer(False, "timer")
        self.assertTrue(window._has_active_timer)  # pomodoro still active
        window.set_has_active_timer(False, "pomodoro")
        self.assertFalse(window._has_active_timer)

        class FakeTray:
            def __init__(self):
                self.shown = False

            def show(self):
                self.shown = True

            def hide(self):
                self.shown = False

        fake_tray = FakeTray()
        window._tray_icon = fake_tray
        self.config.minimize_to_tray = "always"

        window._quitting = True
        event = QCloseEvent()
        window.closeEvent(event)
        self.assertTrue(event.isAccepted())
        self.assertFalse(fake_tray.shown)

        window._quitting = False
        event = QCloseEvent()
        window.closeEvent(event)
        self.assertFalse(event.isAccepted())  # minimized to tray instead
        self.assertTrue(fake_tray.shown)


if __name__ == "__main__":
    unittest.main()

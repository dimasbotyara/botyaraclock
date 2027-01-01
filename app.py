from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStackedWidget,
    QSystemTrayIcon, QMenu, QApplication
)
from PyQt6.QtGui import QFontDatabase, QAction

from config import APP_NAME, Config
from paths import resource_path
from themes import build_stylesheet
from i18n import tr
from widgets.sidebar import Sidebar, PAGE_ORDER


class BotyaraClock(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = Config()
        self._pages: dict[str, QWidget] = {}
        self._nerd_font_family = ""
        # Active countdown sources ("timer", "pomodoro", ...).  A single
        # bool was overwritten by whichever page reported last, so e.g.
        # finishing the timer cleared the flag while Pomodoro still ran.
        self._active_timer_sources: set[str] = set()
        self._has_active_alarm = False
        self._quitting = False
        self._tray_icon = None
        self._tray_show_action = None
        self._tray_quit_action = None

        self._load_fonts()
        self._setup_window()
        self._setup_ui()
        self._setup_tray()
        self._load_pages()

        first_visible = next(
            (
                page_key
                for page_key in self.config.visible_pages
                if page_key in self._pages
            ),
            "clock",
        )
        self.sidebar.set_current_page(first_visible)
        self._switch_page(first_visible)

    def _load_fonts(self):
        fonts_dir = resource_path("fonts")
        if fonts_dir.is_dir():
            for font_file in fonts_dir.glob("*.ttf"):
                font_id = QFontDatabase.addApplicationFont(str(font_file))
                if font_id >= 0:
                    families = QFontDatabase.applicationFontFamilies(font_id)
                    if families:
                        self._nerd_font_family = families[0]

    def _setup_window(self):
        lang = self.config.language
        self.setWindowTitle(str(tr("app_title", lang)))

        if self.config.remember_window_size:
            self.resize(self.config.window_width, self.config.window_height)
        else:
            self.resize(1000, 650)

        self.setMinimumSize(700, 450)
        self.setStyleSheet(build_stylesheet(self.config.theme))

    def _setup_ui(self):
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar(nerd_font_family=self._nerd_font_family)
        self.sidebar.page_changed.connect(self._switch_page)

        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentArea")

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stack, stretch=1)

    def _setup_tray(self):
        if QSystemTrayIcon.isSystemTrayAvailable():
            self._tray_icon = QSystemTrayIcon(self)
            self._tray_icon.setToolTip(APP_NAME)

            tray_menu = QMenu()

            lang = self.config.language

            show_action = QAction(str(tr("app_title", lang)), self)
            show_action.triggered.connect(self._show_from_tray)
            tray_menu.addAction(show_action)
            self._tray_show_action = show_action

            tray_menu.addSeparator()

            quit_action = QAction(str(tr("quit", lang)), self)
            quit_action.triggered.connect(self._quit_app)
            tray_menu.addAction(quit_action)
            self._tray_quit_action = quit_action

            self._tray_icon.setContextMenu(tray_menu)
            self._tray_icon.activated.connect(self._on_tray_activated)

    def _update_tray_texts(self, lang: str):
        if self._tray_show_action is not None:
            self._tray_show_action.setText(str(tr("app_title", lang)))
        if self._tray_quit_action is not None:
            self._tray_quit_action.setText(str(tr("quit", lang)))

    def _quit_app(self):
        # Set the flag before quitting so closeEvent does not mistake a
        # deliberate quit for "minimize to tray" and hide the window.
        self._quitting = True
        if self._tray_icon is not None:
            self._tray_icon.hide()
        QApplication.quit()

    def _load_pages(self):
        from pages.clock import ClockPage
        from pages.binary_clock import BinaryClockPage
        from pages.stopwatch import StopwatchPage
        from pages.timer import TimerPage
        from pages.pomodoro import PomodoroPage
        from pages.alarms import AlarmsPage
        from pages.world_clock import WorldClockPage
        from pages.info import InfoPage
        from pages.settings import SettingsPage

        page_classes = {
            "clock": ClockPage,
            "binary_clock": BinaryClockPage,
            "stopwatch": StopwatchPage,
            "timer": TimerPage,
            "pomodoro": PomodoroPage,
            "alarms": AlarmsPage,
            "world_clock": WorldClockPage,
            "info": InfoPage,
            "settings": SettingsPage,
        }

        for page_key in PAGE_ORDER:
            cls = page_classes.get(page_key)
            if cls:
                if page_key == "settings":
                    page_widget = cls(main_window=self)
                elif page_key == "timer":
                    page_widget = cls(main_window=self)
                elif page_key == "pomodoro":
                    page_widget = cls(main_window=self)
                elif page_key == "alarms":
                    page_widget = cls(main_window=self)
                else:
                    page_widget = cls()
                self._pages[page_key] = page_widget
                self.stack.addWidget(page_widget)

    def _switch_page(self, page_key: str):
        if page_key in self._pages:
            self.stack.setCurrentWidget(self._pages[page_key])
            self.sidebar.set_current_page(page_key)

    def _show_from_tray(self):
        self.showNormal()
        self.activateWindow()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._show_from_tray()

    @property
    def _has_active_timer(self) -> bool:
        return bool(self._active_timer_sources)

    def set_has_active_timer(self, active: bool, source: str = "timer"):
        if active:
            self._active_timer_sources.add(source)
        else:
            self._active_timer_sources.discard(source)

    def set_has_active_alarm(self, active: bool):
        self._has_active_alarm = active

    def apply_theme(self, theme_name: str):
        self.config.theme = theme_name
        self.config.save()
        self.setStyleSheet(build_stylesheet(theme_name))

        for page_key, page_widget in self._pages.items():
            if hasattr(page_widget, "on_theme_changed"):
                page_widget.on_theme_changed()

    def apply_language(self, lang: str):
        self.config.language = lang
        self.config.save()
        self.setWindowTitle(str(tr("app_title", lang)))
        self._update_tray_texts(lang)
        self.sidebar.rebuild()

        for page_key, page_widget in self._pages.items():
            if hasattr(page_widget, "on_language_changed"):
                page_widget.on_language_changed()

    def apply_settings(self):
        # apply_language already rebuilds the sidebar; rebuilding again
        # here was redundant work (and double button churn).
        self.apply_theme(self.config.theme)
        self.apply_language(self.config.language)

        current_page = None
        for key, widget in self._pages.items():
            if self.stack.currentWidget() is widget:
                current_page = key
                break

        if current_page:
            self.sidebar.set_current_page(current_page)

    def closeEvent(self, event):
        if self._quitting:
            if self._tray_icon is not None:
                self._tray_icon.hide()
            event.accept()
            return

        if self.config.remember_window_size:
            self.config.window_width = self.width()
            self.config.window_height = self.height()
            self.config.save()

        tray_mode = self.config.minimize_to_tray

        should_tray = False
        if tray_mode == "always":
            should_tray = True
        elif tray_mode == "smart":
            should_tray = self._has_active_timer or self._has_active_alarm

        if should_tray and self._tray_icon is not None:
            event.ignore()
            self.hide()
            self._tray_icon.show()
        else:
            if self._tray_icon:
                self._tray_icon.hide()
            event.accept()

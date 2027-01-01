from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QComboBox, QCheckBox, QGroupBox,
    QGridLayout, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt

from config import Config, PAGE_ORDER
from themes import THEMES
from i18n import tr


try:
    from importlib.metadata import version as _package_version

    APP_VERSION = _package_version("botyaraclock")
except Exception:  # Running from a source checkout without installation
    APP_VERSION = "0.1.0"


class SettingsPage(QWidget):
    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._main_window = main_window
        self._page_checkboxes: dict[str, QCheckBox] = {}

        self._setup_ui()
        self._load_current_settings()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 24, 32, 24)
        main_layout.setSpacing(0)

        # Title
        self.title_label = QLabel(tr("settings", self.config.language))
        self.title_label.setObjectName("Title")
        main_layout.addWidget(self.title_label)
        main_layout.addSpacing(12)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        self.content_layout = QVBoxLayout(scroll_content)
        self.content_layout.setSpacing(16)
        self.content_layout.setContentsMargins(0, 0, 16, 16)

        # ===== LANGUAGE =====
        self.lang_group = self._make_group(tr("language_label", self.config.language))
        lang_layout = QVBoxLayout()

        self.lang_combo = QComboBox()
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("Русский", "ru")
        self.lang_combo.setFixedHeight(40)
        self.lang_combo.currentIndexChanged.connect(self._on_language_changed)
        lang_layout.addWidget(self.lang_combo)

        self.lang_group.setLayout(lang_layout)
        self.content_layout.addWidget(self.lang_group)

        # ===== THEME =====
        self.theme_group = self._make_group(tr("theme_label", self.config.language))
        theme_layout = QVBoxLayout()

        self.theme_combo = QComboBox()
        lang = self.config.language
        for theme_key, theme_data in THEMES.items():
            name_key = "display_name_ru" if lang == "ru" else "display_name_en"
            display_name = theme_data.get(name_key, theme_key)
            self.theme_combo.addItem(display_name, theme_key)

        self.theme_combo.setFixedHeight(40)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        theme_layout.addWidget(self.theme_combo)

        # Theme preview
        self.theme_preview = QFrame()
        self.theme_preview.setFixedHeight(60)
        self.theme_preview.setObjectName("Card")
        preview_layout = QHBoxLayout(self.theme_preview)
        preview_layout.setContentsMargins(16, 8, 16, 8)

        self.preview_label = QLabel("Aa Bb Cc 12:34:56")
        self.preview_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        preview_layout.addWidget(self.preview_label)

        preview_layout.addStretch()

        self.preview_accent = QFrame()
        self.preview_accent.setFixedSize(32, 32)
        self.preview_accent.setStyleSheet("border-radius: 16px;")
        preview_layout.addWidget(self.preview_accent)

        theme_layout.addWidget(self.theme_preview)

        self.theme_group.setLayout(theme_layout)
        self.content_layout.addWidget(self.theme_group)

        # ===== TIME FORMAT =====
        self.format_group = self._make_group(tr("time_format_label", self.config.language))
        format_layout = QVBoxLayout()

        self.format_combo = QComboBox()
        self.format_combo.addItem("24H (14:30:00)", "24h")
        self.format_combo.addItem("12H (2:30:00 PM)", "12h")
        self.format_combo.setFixedHeight(40)
        self.format_combo.currentIndexChanged.connect(self._on_format_changed)
        format_layout.addWidget(self.format_combo)

        self.format_group.setLayout(format_layout)
        self.content_layout.addWidget(self.format_group)

        # ===== SYSTEM TRAY =====
        self.tray_group = self._make_group(tr("tray_label", self.config.language))
        tray_layout = QVBoxLayout()

        self.tray_combo = QComboBox()
        self.tray_combo.addItem(str(tr("tray_smart", self.config.language)), "smart")
        self.tray_combo.addItem(str(tr("tray_always", self.config.language)), "always")
        self.tray_combo.addItem(str(tr("tray_never", self.config.language)), "never")
        self.tray_combo.setFixedHeight(40)
        self.tray_combo.currentIndexChanged.connect(self._on_tray_changed)
        tray_layout.addWidget(self.tray_combo)

        self.tray_group.setLayout(tray_layout)
        self.content_layout.addWidget(self.tray_group)

        # ===== WINDOW =====
        self.window_group = self._make_group(
            tr("remember_size", self.config.language)
        )
        window_layout = QVBoxLayout()

        self.remember_size_cb = QCheckBox(
            str(tr("remember_size", self.config.language))
        )
        self.remember_size_cb.toggled.connect(self._on_remember_size_changed)
        window_layout.addWidget(self.remember_size_cb)

        self.window_group.setLayout(window_layout)
        self.content_layout.addWidget(self.window_group)

        # ===== VISIBLE PAGES =====
        self.pages_group = self._make_group(
            tr("visible_pages_label", self.config.language)
        )
        pages_layout = QGridLayout()
        pages_layout.setSpacing(8)

        page_keys = [pk for pk in PAGE_ORDER if pk != "settings"]

        row = 0
        col = 0
        for pk in page_keys:
            cb = QCheckBox(str(tr(pk, self.config.language)))
            cb.toggled.connect(self._on_pages_changed)
            pages_layout.addWidget(cb, row, col)
            self._page_checkboxes[pk] = cb

            col += 1
            if col >= 4:
                col = 0
                row += 1

        self.pages_group.setLayout(pages_layout)
        self.content_layout.addWidget(self.pages_group)

        # ===== ACTION BUTTONS =====
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        self.apply_btn = QPushButton(tr("apply", self.config.language))
        self.apply_btn.setObjectName("AccentBtn")
        self.apply_btn.setFixedSize(140, 44)
        self.apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.apply_btn.clicked.connect(self._apply_settings)
        actions_layout.addWidget(self.apply_btn)

        self.reset_btn = QPushButton(tr("reset_settings", self.config.language))
        self.reset_btn.setObjectName("DangerBtn")
        self.reset_btn.setFixedSize(200, 44)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_settings)
        actions_layout.addWidget(self.reset_btn)

        actions_layout.addStretch()

        self.content_layout.addLayout(actions_layout)

        # ===== ABOUT =====
        self.about_group = self._make_group(tr("about", self.config.language))
        about_layout = QVBoxLayout()

        self.about_label = QLabel(str(tr("about_text", self.config.language)))
        self.about_label.setObjectName("Subtitle")
        self.about_label.setWordWrap(True)
        about_layout.addWidget(self.about_label)

        version_label = QLabel(f"v{APP_VERSION}")
        version_label.setObjectName("CardTitle")
        about_layout.addWidget(version_label)

        github_label = QLabel(
            '<a href="https://github.com/dimasbotyara/botyaraclock" '
            'style="color: #3d5afe;">GitHub Repository</a>'
        )
        github_label.setOpenExternalLinks(True)
        about_layout.addWidget(github_label)

        self.about_group.setLayout(about_layout)
        self.content_layout.addWidget(self.about_group)

        self.content_layout.addStretch()

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

    def _make_group(self, title) -> QGroupBox:
        group = QGroupBox(str(title))
        group.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        return group

    def _load_current_settings(self):
        # Language
        lang = self.config.language
        for i in range(self.lang_combo.count()):
            if self.lang_combo.itemData(i) == lang:
                self.lang_combo.setCurrentIndex(i)
                break

        # Theme
        theme = self.config.theme
        for i in range(self.theme_combo.count()):
            if self.theme_combo.itemData(i) == theme:
                self.theme_combo.setCurrentIndex(i)
                break
        self._update_theme_preview(theme)

        # Time format
        fmt = self.config.time_format
        for i in range(self.format_combo.count()):
            if self.format_combo.itemData(i) == fmt:
                self.format_combo.setCurrentIndex(i)
                break

        # Tray
        tray = self.config.minimize_to_tray
        for i in range(self.tray_combo.count()):
            if self.tray_combo.itemData(i) == tray:
                self.tray_combo.setCurrentIndex(i)
                break

        # Remember size
        self.remember_size_cb.setChecked(self.config.remember_window_size)

        # Visible pages
        visible = self.config.visible_pages
        for pk, cb in self._page_checkboxes.items():
            cb.setChecked(pk in visible)

    def _on_language_changed(self, index: int):
        pass  # Applied on "Apply" button click

    def _on_theme_changed(self, index: int):
        theme_key = self.theme_combo.currentData()
        if theme_key:
            self._update_theme_preview(theme_key)

    def _update_theme_preview(self, theme_key: str):
        from themes import get_theme
        theme = get_theme(theme_key)
        self.theme_preview.setStyleSheet(
            f"QFrame#Card {{ background-color: {theme['bg_secondary']}; "
            f"border: 1px solid {theme['border']}; border-radius: 10px; }}"
        )
        self.preview_label.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {theme['text_primary']};"
        )
        self.preview_accent.setStyleSheet(
            f"background-color: {theme['accent']}; border-radius: 16px;"
        )

    def _on_format_changed(self, index: int):
        pass

    def _on_tray_changed(self, index: int):
        pass

    def _on_remember_size_changed(self, checked: bool):
        pass

    def _on_pages_changed(self):
        pass

    def _apply_settings(self):
        # Gather all settings
        new_lang = self.lang_combo.currentData()
        new_theme = self.theme_combo.currentData()
        new_format = self.format_combo.currentData()
        new_tray = self.tray_combo.currentData()
        new_remember = self.remember_size_cb.isChecked()

        new_pages = []
        for pk, cb in self._page_checkboxes.items():
            if cb.isChecked():
                new_pages.append(pk)

        # Ensure at least one page is visible
        if not new_pages:
            new_pages = ["clock"]
            self._page_checkboxes["clock"].setChecked(True)

        # Apply to config
        self.config.language = new_lang
        self.config.theme = new_theme
        self.config.time_format = new_format
        self.config.minimize_to_tray = new_tray
        self.config.remember_window_size = new_remember
        self.config.visible_pages = new_pages
        self.config.save()

        # Update UI
        if self._main_window:
            self._main_window.apply_settings()

        # Refresh this page's own labels
        self._refresh_labels()

    def _reset_settings(self):
        lang = self.config.language

        msg = QMessageBox(self)
        msg.setWindowTitle(str(tr("reset_settings", lang)))
        msg.setText(
            "Are you sure you want to reset all settings to defaults?"
            if lang == "en" else
            "Вы уверены, что хотите сбросить все настройки?"
        )
        msg.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        from themes import build_stylesheet
        msg.setStyleSheet(build_stylesheet(self.config.theme))

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.config.reset()
            self._load_current_settings()

            if self._main_window:
                self._main_window.apply_settings()

            self._refresh_labels()

    def _refresh_labels(self):
        lang = self.config.language

        self.title_label.setText(str(tr("settings", lang)))
        self.lang_group.setTitle(str(tr("language_label", lang)))
        self.theme_group.setTitle(str(tr("theme_label", lang)))
        self.format_group.setTitle(str(tr("time_format_label", lang)))
        self.tray_group.setTitle(str(tr("tray_label", lang)))
        self.window_group.setTitle(str(tr("remember_size", lang)))
        self.pages_group.setTitle(str(tr("visible_pages_label", lang)))
        self.about_group.setTitle(str(tr("about", lang)))
        self.about_label.setText(str(tr("about_text", lang)))

        self.apply_btn.setText(str(tr("apply", lang)))
        self.reset_btn.setText(str(tr("reset_settings", lang)))

        self.remember_size_cb.setText(str(tr("remember_size", lang)))

        # Update tray combo texts
        self.tray_combo.setItemText(0, str(tr("tray_smart", lang)))
        self.tray_combo.setItemText(1, str(tr("tray_always", lang)))
        self.tray_combo.setItemText(2, str(tr("tray_never", lang)))

        # Update theme combo texts
        for i in range(self.theme_combo.count()):
            theme_key = self.theme_combo.itemData(i)
            if theme_key and theme_key in THEMES:
                name_key = "display_name_ru" if lang == "ru" else "display_name_en"
                display_name = THEMES[theme_key].get(name_key, theme_key)
                self.theme_combo.setItemText(i, display_name)

        # Update page checkboxes
        for pk, cb in self._page_checkboxes.items():
            cb.setText(str(tr(pk, lang)))

    def on_language_changed(self):
        self._refresh_labels()
        self._load_current_settings()

    def on_theme_changed(self):
        theme = self.config.theme
        self._update_theme_preview(theme)

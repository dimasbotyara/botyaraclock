from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QWidget, QStackedWidget, QRadioButton, QButtonGroup,
    QCheckBox, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt

from config import Config, DEFAULT_CONFIG, PAGE_ORDER
from themes import THEMES, build_stylesheet
from i18n import tr


class SetupWizard(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._selected_lang = "en"
        self._selected_theme = "dark"
        self._selected_format = "24h"
        self._selected_pages = list(DEFAULT_CONFIG["visible_pages"])
        self._page_titles: dict[str, QLabel] = {}
        self._theme_name_labels: list[tuple[str, QLabel]] = []

        self.setWindowTitle("botyaraclock setup")
        self.setMinimumSize(600, 500)
        self.setMaximumSize(800, 650)
        self.setModal(True)

        self.setStyleSheet(build_stylesheet("dark"))

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        self._build_page_language()
        self._build_page_theme()
        self._build_page_format()
        self._build_page_pages()
        self._build_page_finish()

        nav_bar = QWidget()
        nav_bar.setStyleSheet("background-color: transparent;")
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(24, 12, 24, 16)

        self.back_btn = QPushButton(tr("back", self._selected_lang))
        self.back_btn.setObjectName("AccentBtn")
        self.back_btn.setFixedWidth(120)
        self.back_btn.clicked.connect(self._go_back)

        self.next_btn = QPushButton(tr("next", self._selected_lang))
        self.next_btn.setObjectName("AccentBtn")
        self.next_btn.setFixedWidth(120)
        self.next_btn.clicked.connect(self._go_next)

        self.skip_btn = QPushButton(tr("skip", self._selected_lang))
        self.skip_btn.setFixedWidth(120)
        self.skip_btn.clicked.connect(self._skip)

        nav_layout.addWidget(self.skip_btn)
        nav_layout.addStretch()
        nav_layout.addWidget(self.back_btn)
        nav_layout.addWidget(self.next_btn)

        main_layout.addWidget(nav_bar)

        self._update_nav()

    def _make_page(self, title_key: str) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 32, 40, 16)
        layout.setSpacing(16)

        title = QLabel(tr(title_key, self._selected_lang))
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        # Remember the label so its text can be retranslated when the
        # user switches language mid-wizard.
        self._page_titles[title_key] = title

        return page, layout

    def _build_page_language(self):
        page, layout = self._make_page("setup_welcome")

        subtitle = QLabel(tr("setup_language", self._selected_lang))
        subtitle.setObjectName("Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        self._lang_subtitle = subtitle

        layout.addSpacing(16)

        self.lang_group = QButtonGroup(self)

        lang_options = [
            ("en", "English"),
            ("ru", "Русский"),
        ]

        for lang_code, lang_name in lang_options:
            radio = QRadioButton(lang_name)
            radio.setStyleSheet("font-size: 18px; padding: 12px;")
            radio.setChecked(lang_code == self._selected_lang)
            radio.toggled.connect(lambda checked, lc=lang_code: self._on_lang_changed(lc, checked))
            self.lang_group.addButton(radio)
            layout.addWidget(radio, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        self.stack.addWidget(page)
        self._lang_page = page

    def _build_page_theme(self):
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(24, 24, 24, 8)
        page_layout.setSpacing(12)

        self.theme_title = QLabel(tr("setup_theme", self._selected_lang))
        self.theme_title.setObjectName("Title")
        self.theme_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        page_layout.addWidget(self.theme_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        self.theme_grid = QVBoxLayout(scroll_content)
        self.theme_grid.setSpacing(6)

        self.theme_group = QButtonGroup(self)

        for theme_key, theme_data in THEMES.items():
            radio = QRadioButton()
            frame = QFrame()
            frame.setFixedHeight(52)
            frame.setStyleSheet(
                f"background-color: {theme_data['bg_primary']}; "
                f"border: 2px solid {theme_data['border']}; "
                f"border-radius: 8px;"
            )
            frame_layout = QHBoxLayout(frame)
            frame_layout.setContentsMargins(16, 4, 16, 4)

            name_lang_key = "display_name_ru" if self._selected_lang == "ru" else "display_name_en"
            name_label = QLabel(theme_data.get(name_lang_key, theme_key))
            name_label.setStyleSheet(f"color: {theme_data['text_primary']}; font-size: 14px; font-weight: bold;")
            self._theme_name_labels.append((theme_key, name_label))

            accent_preview = QFrame()
            accent_preview.setFixedSize(24, 24)
            accent_preview.setStyleSheet(
                f"background-color: {theme_data['accent']}; border-radius: 12px;"
            )

            frame_layout.addWidget(name_label)
            frame_layout.addStretch()
            frame_layout.addWidget(accent_preview)

            container = QWidget()
            container_layout = QHBoxLayout(container)
            container_layout.setContentsMargins(0, 0, 0, 0)
            container_layout.setSpacing(8)

            radio.setChecked(theme_key == self._selected_theme)
            radio.toggled.connect(
                lambda checked, tk=theme_key: self._on_theme_changed(tk, checked)
            )
            self.theme_group.addButton(radio)

            container_layout.addWidget(radio)
            container_layout.addWidget(frame, stretch=1)

            self.theme_grid.addWidget(container)

        self.theme_grid.addStretch()
        scroll.setWidget(scroll_content)
        page_layout.addWidget(scroll)

        self.stack.addWidget(page)
        self._theme_page = page

    def _build_page_format(self):
        page, layout = self._make_page("setup_time_format")

        layout.addSpacing(24)

        self.format_group = QButtonGroup(self)

        format_24 = QRadioButton("24H — 14:30:00")
        format_24.setStyleSheet("font-size: 20px; padding: 16px;")
        format_24.setChecked(True)
        format_24.toggled.connect(lambda checked: self._on_format_changed("24h", checked))
        self.format_group.addButton(format_24)
        layout.addWidget(format_24, alignment=Qt.AlignmentFlag.AlignCenter)

        format_12 = QRadioButton("12H — 2:30:00 PM")
        format_12.setStyleSheet("font-size: 20px; padding: 16px;")
        format_12.toggled.connect(lambda checked: self._on_format_changed("12h", checked))
        self.format_group.addButton(format_12)
        layout.addWidget(format_12, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        self.stack.addWidget(page)
        self._format_page = page

    def _build_page_pages(self):
        page, layout = self._make_page("setup_pages")

        layout.addSpacing(8)

        self._page_checkboxes = {}

        page_keys = [pk for pk in PAGE_ORDER if pk != "settings"]

        for pk in page_keys:
            cb = QCheckBox(str(tr(pk, self._selected_lang)))
            cb.setStyleSheet("font-size: 16px; padding: 8px;")
            cb.setChecked(pk in self._selected_pages)
            cb.toggled.connect(lambda checked, key=pk: self._on_page_toggled(key, checked))
            layout.addWidget(cb)
            self._page_checkboxes[pk] = cb

        layout.addStretch()
        self.stack.addWidget(page)
        self._pages_page = page

    def _build_page_finish(self):
        page, layout = self._make_page("setup_finish")

        layout.addStretch()

        emoji_label = QLabel("🎉")
        emoji_label.setStyleSheet("font-size: 64px;")
        emoji_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(emoji_label)

        self.finish_text = QLabel(tr("setup_finish", self._selected_lang))
        self.finish_text.setObjectName("Subtitle")
        self.finish_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.finish_text.setWordWrap(True)
        layout.addWidget(self.finish_text)

        layout.addStretch()
        self.stack.addWidget(page)
        self._finish_page = page

    def _on_lang_changed(self, lang_code: str, checked: bool):
        if checked:
            self._selected_lang = lang_code
            self._update_all_texts()

    def _on_theme_changed(self, theme_key: str, checked: bool):
        if checked:
            self._selected_theme = theme_key
            self.setStyleSheet(build_stylesheet(theme_key))

    def _on_format_changed(self, fmt: str, checked: bool):
        if checked:
            self._selected_format = fmt

    def _on_page_toggled(self, page_key: str, checked: bool):
        if checked and page_key not in self._selected_pages:
            self._selected_pages.append(page_key)
        elif not checked and page_key in self._selected_pages:
            self._selected_pages.remove(page_key)

    def _update_all_texts(self):
        lang = self._selected_lang

        self.back_btn.setText(str(tr("back", lang)))
        self.skip_btn.setText(str(tr("skip", lang)))

        idx = self.stack.currentIndex()
        total = self.stack.count()
        if idx == total - 1:
            self.next_btn.setText(str(tr("finish", lang)))
        else:
            self.next_btn.setText(str(tr("next", lang)))

        for pk, cb in self._page_checkboxes.items():
            cb.setText(str(tr(pk, lang)))

        self.theme_title.setText(str(tr("setup_theme", lang)))
        self.finish_text.setText(str(tr("setup_finish", lang)))

        # Page titles created by _make_page plus the language subtitle
        # previously stayed in English after a mid-wizard language switch.
        for title_key, title_label in self._page_titles.items():
            title_label.setText(str(tr(title_key, lang)))
        self._lang_subtitle.setText(str(tr("setup_language", lang)))

        name_key = "display_name_ru" if lang == "ru" else "display_name_en"
        for theme_key, name_label in self._theme_name_labels:
            name_label.setText(THEMES[theme_key].get(name_key, theme_key))

    def _update_nav(self):
        idx = self.stack.currentIndex()
        total = self.stack.count()
        lang = self._selected_lang

        self.back_btn.setVisible(idx > 0)

        if idx == total - 1:
            self.next_btn.setText(str(tr("finish", lang)))
        else:
            self.next_btn.setText(str(tr("next", lang)))

    def _go_back(self):
        idx = self.stack.currentIndex()
        if idx > 0:
            self.stack.setCurrentIndex(idx - 1)
            self._update_nav()

    def _go_next(self):
        idx = self.stack.currentIndex()
        total = self.stack.count()
        if idx < total - 1:
            self.stack.setCurrentIndex(idx + 1)
            self._update_nav()
        else:
            self._apply_and_close()

    def _skip(self):
        self._selected_lang = "en"
        self._selected_theme = "dark"
        self._selected_format = "24h"
        self._selected_pages = list(DEFAULT_CONFIG["visible_pages"])
        self._apply_and_close()

    def _apply_and_close(self):
        self.config.language = self._selected_lang
        self.config.theme = self._selected_theme
        self.config.time_format = self._selected_format

        # Store pages in canonical order (toggle order depended on the
        # sequence of clicks) and never allow an empty sidebar.
        ordered_pages = [
            pk
            for pk in PAGE_ORDER
            if pk != "settings" and pk in self._selected_pages
        ]
        self.config.visible_pages = ordered_pages if ordered_pages else ["clock"]

        self.config.first_run = False
        self.config.save()
        self.accept()

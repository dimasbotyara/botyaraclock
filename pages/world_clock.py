from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QLineEdit, QDialog,
    QDialogButtonBox, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt

import pytz

from config import Config
from i18n import tr
from time_utils import format_utc_offset, start_second_aligned_timer


ALL_TIMEZONES = [
    {"name_en": "London", "name_ru": "Лондон", "timezone": "Europe/London"},
    {"name_en": "New York", "name_ru": "Нью-Йорк", "timezone": "America/New_York"},
    {"name_en": "Los Angeles", "name_ru": "Лос-Анджелес", "timezone": "America/Los_Angeles"},
    {"name_en": "Chicago", "name_ru": "Чикаго", "timezone": "America/Chicago"},
    {"name_en": "Toronto", "name_ru": "Торонто", "timezone": "America/Toronto"},
    {"name_en": "São Paulo", "name_ru": "Сан-Паулу", "timezone": "America/Sao_Paulo"},
    {"name_en": "Mexico City", "name_ru": "Мехико", "timezone": "America/Mexico_City"},
    {"name_en": "Paris", "name_ru": "Париж", "timezone": "Europe/Paris"},
    {"name_en": "Berlin", "name_ru": "Берлин", "timezone": "Europe/Berlin"},
    {"name_en": "Rome", "name_ru": "Рим", "timezone": "Europe/Rome"},
    {"name_en": "Madrid", "name_ru": "Мадрид", "timezone": "Europe/Madrid"},
    {"name_en": "Amsterdam", "name_ru": "Амстердам", "timezone": "Europe/Amsterdam"},
    {"name_en": "Moscow", "name_ru": "Москва", "timezone": "Europe/Moscow"},
    {"name_en": "Istanbul", "name_ru": "Стамбул", "timezone": "Europe/Istanbul"},
    {"name_en": "Kyiv", "name_ru": "Киев", "timezone": "Europe/Kyiv"},
    {"name_en": "Warsaw", "name_ru": "Варшава", "timezone": "Europe/Warsaw"},
    {"name_en": "Athens", "name_ru": "Афины", "timezone": "Europe/Athens"},
    {"name_en": "Helsinki", "name_ru": "Хельсинки", "timezone": "Europe/Helsinki"},
    {"name_en": "Dubai", "name_ru": "Дубай", "timezone": "Asia/Dubai"},
    {"name_en": "Tokyo", "name_ru": "Токио", "timezone": "Asia/Tokyo"},
    {"name_en": "Shanghai", "name_ru": "Шанхай", "timezone": "Asia/Shanghai"},
    {"name_en": "Hong Kong", "name_ru": "Гонконг", "timezone": "Asia/Hong_Kong"},
    {"name_en": "Singapore", "name_ru": "Сингапур", "timezone": "Asia/Singapore"},
    {"name_en": "Seoul", "name_ru": "Сеул", "timezone": "Asia/Seoul"},
    {"name_en": "Delhi", "name_ru": "Дели", "timezone": "Asia/Kolkata"},
    {"name_en": "Bangkok", "name_ru": "Бангкок", "timezone": "Asia/Bangkok"},
    {"name_en": "Jakarta", "name_ru": "Джакарта", "timezone": "Asia/Jakarta"},
    {"name_en": "Taipei", "name_ru": "Тайбэй", "timezone": "Asia/Taipei"},
    {"name_en": "Tehran", "name_ru": "Тегеран", "timezone": "Asia/Tehran"},
    {"name_en": "Riyadh", "name_ru": "Эр-Рияд", "timezone": "Asia/Riyadh"},
    {"name_en": "Sydney", "name_ru": "Сидней", "timezone": "Australia/Sydney"},
    {"name_en": "Melbourne", "name_ru": "Мельбурн", "timezone": "Australia/Melbourne"},
    {"name_en": "Auckland", "name_ru": "Окленд", "timezone": "Pacific/Auckland"},
    {"name_en": "Cairo", "name_ru": "Каир", "timezone": "Africa/Cairo"},
    {"name_en": "Johannesburg", "name_ru": "Йоханнесбург", "timezone": "Africa/Johannesburg"},
    {"name_en": "Lagos", "name_ru": "Лагос", "timezone": "Africa/Lagos"},
    {"name_en": "Nairobi", "name_ru": "Найроби", "timezone": "Africa/Nairobi"},
    {"name_en": "Honolulu", "name_ru": "Гонолулу", "timezone": "Pacific/Honolulu"},
    {"name_en": "Anchorage", "name_ru": "Анкоридж", "timezone": "America/Anchorage"},
    {"name_en": "Buenos Aires", "name_ru": "Буэнос-Айрес", "timezone": "America/Argentina/Buenos_Aires"},
]


class AddCityDialog(QDialog):
    """Dialog to search and add a city."""

    def __init__(self, config: Config, existing_timezones: list, parent=None):
        super().__init__(parent)
        self.config = config
        self._existing = existing_timezones
        self._selected = None
        lang = config.language

        self.setWindowTitle(str(tr("add_city", lang)))
        self.setMinimumSize(400, 500)
        self.setModal(True)

        self._setup_ui()

    def _setup_ui(self):
        lang = self.config.language
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(str(tr("search_city", lang)))
        self.search_input.setFixedHeight(40)
        self.search_input.textChanged.connect(self._filter_list)
        layout.addWidget(self.search_input)

        self.city_list = QListWidget()
        self.city_list.setMinimumHeight(350)
        self.city_list.itemDoubleClicked.connect(self._on_double_click)
        layout.addWidget(self.city_list)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self._populate_list()

    def _populate_list(self):
        lang = self.config.language
        name_key = "name_ru" if lang == "ru" else "name_en"

        self.city_list.clear()
        for city in ALL_TIMEZONES:
            tz = city["timezone"]
            if tz in self._existing:
                continue

            display = f"{city[name_key]}  ({tz})"
            item = QListWidgetItem(display)
            item.setData(Qt.ItemDataRole.UserRole, city)
            self.city_list.addItem(item)

    def _filter_list(self, text: str):
        search = text.lower().strip()
        for i in range(self.city_list.count()):
            item = self.city_list.item(i)
            city = item.data(Qt.ItemDataRole.UserRole)
            name_en = city.get("name_en", "").lower()
            name_ru = city.get("name_ru", "").lower()
            tz = city.get("timezone", "").lower()
            visible = (
                search in name_en or
                search in name_ru or
                search in tz
            )
            item.setHidden(not visible)

    def _on_double_click(self, item: QListWidgetItem):
        self._selected = item.data(Qt.ItemDataRole.UserRole)
        self.accept()

    def _on_accept(self):
        current = self.city_list.currentItem()
        if current:
            self._selected = current.data(Qt.ItemDataRole.UserRole)
            self.accept()

    def get_selected_city(self) -> dict | None:
        return self._selected


class WorldClockCard(QFrame):
    """Card for displaying a single timezone."""

    def __init__(self, city_data: dict, config: Config, parent=None):
        super().__init__(parent)
        self.config = config
        self.city_data = city_data
        self.setObjectName("Card")
        self.setFixedHeight(90)

        self._setup_ui()

    def _setup_ui(self):
        lang = self.config.language
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Left — city info
        left = QVBoxLayout()
        left.setSpacing(2)

        name_key = "name_ru" if lang == "ru" else "name_en"
        city_name = self.city_data.get(name_key, self.city_data.get("name_en", ""))

        name_label = QLabel(city_name)
        name_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        left.addWidget(name_label)

        tz_name = self.city_data.get("timezone", "")
        tz_label = QLabel(tz_name)
        tz_label.setObjectName("CardTitle")
        left.addWidget(tz_label)

        layout.addLayout(left, stretch=1)

        # Center — offset
        self.offset_label = QLabel()
        self.offset_label.setObjectName("CardTitle")
        self.offset_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.offset_label.setFixedWidth(80)
        layout.addWidget(self.offset_label)

        # Right — time
        self.time_label = QLabel()
        self.time_label.setStyleSheet("font-size: 28px; font-weight: bold;")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.time_label.setFixedWidth(140)
        layout.addWidget(self.time_label)

        # Delete button
        self.delete_btn = QPushButton("×")
        self.delete_btn.setFixedSize(32, 32)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setStyleSheet(
            "font-size: 18px; font-weight: bold; border-radius: 16px;"
        )
        layout.addWidget(self.delete_btn)

    def update_time(self):
        tz_name = self.city_data.get("timezone", "UTC")
        fmt = self.config.time_format

        try:
            tz = pytz.timezone(tz_name)
            now = datetime.now(tz)
        except Exception:
            now = datetime.now()

        if fmt == "12h":
            h = now.hour % 12
            if h == 0:
                h = 12
            ampm = "AM" if now.hour < 12 else "PM"
            self.time_label.setText(f"{h}:{now.minute:02d}:{now.second:02d} {ampm}")
        else:
            self.time_label.setText(f"{now.hour:02d}:{now.minute:02d}:{now.second:02d}")

        # Calculate UTC offset (helper handles negative fractional
        # offsets such as -3:30 correctly).
        self.offset_label.setText(format_utc_offset(now.utcoffset()))


class WorldClockPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._cards: list[WorldClockCard] = []

        self._setup_ui()
        self._load_cities()

        self._timer = start_second_aligned_timer(self, self._update_all)
        self._update_all()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 24, 32, 24)
        main_layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()

        self.title_label = QLabel(tr("world_clock", self.config.language))
        self.title_label.setObjectName("Title")
        header_layout.addWidget(self.title_label)

        header_layout.addStretch()

        self.add_btn = QPushButton(f"+ {tr('add_city', self.config.language)}")
        self.add_btn.setObjectName("AccentBtn")
        self.add_btn.setFixedHeight(40)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self._add_city)
        header_layout.addWidget(self.add_btn)

        main_layout.addLayout(header_layout)

        # Local time card
        self.local_frame = QFrame()
        self.local_frame.setObjectName("Card")
        self.local_frame.setFixedHeight(80)

        local_layout = QHBoxLayout(self.local_frame)
        local_layout.setContentsMargins(16, 12, 16, 12)

        self.local_name = QLabel(tr("local_time", self.config.language))
        self.local_name.setStyleSheet("font-size: 16px; font-weight: bold;")
        local_layout.addWidget(self.local_name, stretch=1)

        self.local_time_label = QLabel()
        self.local_time_label.setStyleSheet("font-size: 28px; font-weight: bold;")
        self.local_time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        local_layout.addWidget(self.local_time_label)

        main_layout.addWidget(self.local_frame)

        # Scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(8)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll)

    def _load_cities(self):
        for card in self._cards:
            self.scroll_layout.removeWidget(card)
            card.deleteLater()
        self._cards.clear()

        cities = self.config.world_clock_cities
        for city in cities:
            self._create_city_card(city)

    def _create_city_card(self, city_data: dict):
        card = WorldClockCard(city_data, self.config)
        timezone_name = city_data.get("timezone", "") if isinstance(city_data, dict) else ""
        card.delete_btn.clicked.connect(
            lambda tz=timezone_name: self._remove_city(tz)
        )
        self._cards.append(card)
        self.scroll_layout.addWidget(card)

    def _add_city(self):
        existing = [
            c.get("timezone")
            for c in self.config.world_clock_cities
            if isinstance(c, dict)
        ]
        dialog = AddCityDialog(self.config, existing, parent=self)

        from themes import build_stylesheet
        dialog.setStyleSheet(build_stylesheet(self.config.theme))

        if dialog.exec() == QDialog.DialogCode.Accepted:
            city = dialog.get_selected_city()
            if city:
                # Copy the dict: the dialog returns a reference to the
                # shared ALL_TIMEZONES entry.
                city = dict(city)
                cities = self.config.world_clock_cities
                cities.append(city)
                self.config.world_clock_cities = cities
                self.config.save()
                self._create_city_card(city)

    def _remove_city(self, timezone: str):
        cities = self.config.world_clock_cities
        cities = [
            c
            for c in cities
            if not (isinstance(c, dict) and c.get("timezone") == timezone)
        ]
        self.config.world_clock_cities = cities
        self.config.save()
        self._load_cities()

    def _update_all(self):
        now = datetime.now()
        fmt = self.config.time_format

        if fmt == "12h":
            h = now.hour % 12
            if h == 0:
                h = 12
            ampm = "AM" if now.hour < 12 else "PM"
            self.local_time_label.setText(
                f"{h}:{now.minute:02d}:{now.second:02d} {ampm}"
            )
        else:
            self.local_time_label.setText(
                f"{now.hour:02d}:{now.minute:02d}:{now.second:02d}"
            )

        for card in self._cards:
            card.update_time()

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("world_clock", lang)))
        self.add_btn.setText(f"+ {tr('add_city', lang)}")
        self.local_name.setText(str(tr("local_time", lang)))
        self._load_cities()

    def on_theme_changed(self):
        self._load_cities()

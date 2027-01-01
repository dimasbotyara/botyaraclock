import math
import time as time_module
from datetime import datetime, timezone, timedelta
import calendar

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame,
    QScrollArea, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt

from config import Config
from i18n import tr
from time_utils import format_utc_offset, start_second_aligned_timer, total_iso_weeks


class InfoCard(QFrame):
    """A single info card with title and value."""

    def __init__(self, title: str = "", value: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("InfoCard")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumHeight(70)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("CardTitle")

        self.value_label = QLabel(value)
        self.value_label.setObjectName("CardValue")
        self.value_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_title(self, text: str):
        self.title_label.setText(text)

    def set_value(self, text: str):
        self.value_label.setText(text)


class InfoPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._cards: dict[str, InfoCard] = {}

        self._setup_ui()

        self._timer = start_second_aligned_timer(self, self._update_info)
        self._update_info()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 24, 32, 24)
        main_layout.setSpacing(12)

        # Title
        self.title_label = QLabel(tr("info_title", self.config.language))
        self.title_label.setObjectName("Title")
        main_layout.addWidget(self.title_label)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        self.grid = QGridLayout(scroll_content)
        self.grid.setSpacing(10)
        self.grid.setContentsMargins(0, 8, 0, 8)

        # Define all info fields
        card_definitions = [
            ("current_time", "current_time"),
            ("current_time_ms", "current_time"),
            ("current_date", "current_date"),
            ("day_of_week", "day_of_week"),
            ("day_of_year", "day_of_year"),
            ("week_of_year", "week_of_year"),
            ("quarter", "quarter"),
            ("days_left_month", "days_left_month"),
            ("days_left_year", "days_left_year"),
            ("leap_year", "leap_year"),
            ("unix_timestamp", "unix_timestamp"),
            ("julian_date", "julian_date"),
            ("iso_format", "iso_format"),
            ("utc_offset", "utc_offset"),
            ("dst_active", "dst_active"),
            ("internet_time", "internet_time"),
            ("moon_phase", "moon_phase"),
            ("sunrise", "sunrise"),
            ("sunset", "sunset"),
        ]

        row = 0
        col = 0
        columns = 3

        for card_key, title_key in card_definitions:
            card = InfoCard()
            self._cards[card_key] = card
            self.grid.addWidget(card, row, col)

            col += 1
            if col >= columns:
                col = 0
                row += 1

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

    def _update_info(self):
        now = datetime.now()
        utc_now = datetime.now(timezone.utc)
        lang = self.config.language
        fmt = self.config.time_format

        # Current time
        if fmt == "12h":
            h = now.hour % 12
            if h == 0:
                h = 12
            ampm = "AM" if now.hour < 12 else "PM"
            time_str = f"{h}:{now.minute:02d}:{now.second:02d} {ampm}"
        else:
            time_str = f"{now.hour:02d}:{now.minute:02d}:{now.second:02d}"

        self._set_card("current_time", tr("current_time", lang), time_str)

        # Current time with milliseconds
        ms = now.microsecond // 1000
        if fmt == "12h":
            time_ms_str = f"{h}:{now.minute:02d}:{now.second:02d}.{ms:03d} {ampm}"
        else:
            time_ms_str = f"{now.hour:02d}:{now.minute:02d}:{now.second:02d}.{ms:03d}"

        title_ms = f"{tr('current_time', lang)} (ms)" if lang == "en" else f"{tr('current_time', lang)} (мс)"
        self._set_card("current_time_ms", title_ms, time_ms_str)

        # Current date
        month_names = tr("month_names", lang)
        if isinstance(month_names, list):
            month_name = month_names[now.month - 1]
            date_str = f"{now.day} {month_name} {now.year}"
        else:
            date_str = now.strftime("%d %B %Y")

        self._set_card("current_date", tr("current_date", lang), date_str)

        # Day of week
        day_names = tr("day_names_en", lang)
        if isinstance(day_names, list):
            day_name = day_names[now.weekday()]
        else:
            day_name = now.strftime("%A")

        self._set_card("day_of_week", tr("day_of_week", lang), day_name)

        # Day of year
        day_of_year = now.timetuple().tm_yday
        total_days = 366 if calendar.isleap(now.year) else 365
        self._set_card(
            "day_of_year", tr("day_of_year", lang),
            f"{day_of_year} / {total_days}"
        )

        # Week of year (ISO years have 52 or 53 weeks)
        week_num = now.isocalendar()[1]
        self._set_card(
            "week_of_year", tr("week_of_year", lang),
            f"{week_num} / {total_iso_weeks(now.year)}"
        )

        # Quarter
        quarter = (now.month - 1) // 3 + 1
        self._set_card("quarter", tr("quarter", lang), f"Q{quarter}")

        # Days left in month
        days_in_month = calendar.monthrange(now.year, now.month)[1]
        days_left_m = days_in_month - now.day
        self._set_card(
            "days_left_month", tr("days_left_month", lang),
            str(days_left_m)
        )

        # Days left in year
        days_left_y = total_days - day_of_year
        self._set_card(
            "days_left_year", tr("days_left_year", lang),
            str(days_left_y)
        )

        # Leap year
        is_leap = calendar.isleap(now.year)
        leap_str = str(tr("yes", lang)) if is_leap else str(tr("no", lang))
        self._set_card("leap_year", tr("leap_year", lang), leap_str)

        # Unix timestamp
        unix_ts = int(time_module.time())
        self._set_card("unix_timestamp", tr("unix_timestamp", lang), str(unix_ts))

        # Julian date (must be based on UTC, not local wall time)
        julian = self._calculate_julian_date(utc_now)
        self._set_card(
            "julian_date", tr("julian_date", lang),
            f"{julian:.5f}"
        )

        # ISO 8601
        iso_str = now.isoformat()
        self._set_card("iso_format", tr("iso_format", lang), iso_str)

        # UTC offset (helper handles negative fractional offsets correctly)
        offset_str = format_utc_offset(now.astimezone().utcoffset()) or "N/A"

        self._set_card("utc_offset", tr("utc_offset", lang), offset_str)

        # DST active
        is_dst = bool(time_module.daylight and time_module.localtime().tm_isdst)
        dst_str = str(tr("yes", lang)) if is_dst else str(tr("no", lang))
        self._set_card("dst_active", tr("dst_active", lang), dst_str)

        # Swatch Internet Time
        swatch = self._calculate_swatch_time(utc_now)
        self._set_card("internet_time", tr("internet_time", lang), f"@{swatch:.2f}")

        # Moon phase (reference new moon is in UTC)
        moon_phase, moon_name_key = self._calculate_moon_phase(utc_now)
        moon_emoji = self._moon_emoji(moon_phase)
        moon_name = str(tr(moon_name_key, lang))
        self._set_card(
            "moon_phase", tr("moon_phase", lang),
            f"{moon_emoji}  {moon_name} ({moon_phase:.0%})"
        )

        # Sunrise / Sunset (approximate)
        sunrise_time, sunset_time = self._approximate_sun_times(now)
        self._set_card("sunrise", tr("sunrise", lang), sunrise_time)
        self._set_card("sunset", tr("sunset", lang), sunset_time)

    def _set_card(self, key: str, title, value: str):
        if key in self._cards:
            self._cards[key].set_title(str(title))
            self._cards[key].set_value(value)

    @staticmethod
    def _as_utc_naive(dt: datetime) -> datetime:
        """Return ``dt`` as a naive UTC datetime.

        Aware datetimes are converted to UTC; naive datetimes are assumed
        to already be UTC (the reference values below are defined in UTC).
        """

        if dt.tzinfo is not None:
            return dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt

    @staticmethod
    def _calculate_julian_date(dt: datetime) -> float:
        dt = InfoPage._as_utc_naive(dt)
        a = (14 - dt.month) // 12
        y = dt.year + 4800 - a
        m = dt.month + 12 * a - 3

        jdn = (
            dt.day
            + (153 * m + 2) // 5
            + 365 * y
            + y // 4
            - y // 100
            + y // 400
            - 32045
        )

        jd = (
            jdn
            + (dt.hour - 12) / 24.0
            + dt.minute / 1440.0
            + dt.second / 86400.0
            + dt.microsecond / 86400_000_000.0
        )
        return jd

    @staticmethod
    def _calculate_swatch_time(utc_now: datetime) -> float:
        bmt = utc_now + timedelta(hours=1)
        midnight = bmt.replace(hour=0, minute=0, second=0, microsecond=0)
        seconds_since = (bmt - midnight).total_seconds()
        beats = seconds_since / 86.4
        return beats

    @staticmethod
    def _calculate_moon_phase(dt: datetime) -> tuple[float, str]:
        """
        Calculate moon phase using a simple synodic month approximation.
        Returns (phase_fraction 0.0-1.0, phase_name_key).
        """
        # Known new moon: January 6, 2000 18:14 UTC
        known_new_moon = datetime(2000, 1, 6, 18, 14, 0)
        synodic_month = 29.53058867

        utc_dt = InfoPage._as_utc_naive(dt)
        diff = (utc_dt - known_new_moon).total_seconds() / 86400.0
        phase = (diff % synodic_month) / synodic_month

        if phase < 0.0625:
            name = "new_moon"
        elif phase < 0.1875:
            name = "waxing_crescent"
        elif phase < 0.3125:
            name = "first_quarter"
        elif phase < 0.4375:
            name = "waxing_gibbous"
        elif phase < 0.5625:
            name = "full_moon"
        elif phase < 0.6875:
            name = "waning_gibbous"
        elif phase < 0.8125:
            name = "last_quarter"
        elif phase < 0.9375:
            name = "waning_crescent"
        else:
            name = "new_moon"

        return phase, name

    @staticmethod
    def _moon_emoji(phase: float) -> str:
        if phase < 0.0625:
            return "🌑"
        elif phase < 0.1875:
            return "🌒"
        elif phase < 0.3125:
            return "🌓"
        elif phase < 0.4375:
            return "🌔"
        elif phase < 0.5625:
            return "🌕"
        elif phase < 0.6875:
            return "🌖"
        elif phase < 0.8125:
            return "🌗"
        elif phase < 0.9375:
            return "🌘"
        else:
            return "🌑"

    @staticmethod
    def _approximate_sun_times(dt: datetime) -> tuple[str, str]:
        """
        Very rough approximation of sunrise/sunset for ~50°N latitude.
        For accurate data you'd need a proper library + location.
        """
        day_of_year = dt.timetuple().tm_yday

        # Approximate day length variation (hours) at ~50°N
        # Summer solstice ~16.5h, winter solstice ~7.5h
        avg_day = 12.0
        amplitude = 4.5
        day_length = avg_day + amplitude * math.cos(
            math.radians((day_of_year - 172) * 360.0 / 365.0)
        )

        # Solar noon approximately at 12:00
        sunrise_hour = 12.0 - day_length / 2.0
        sunset_hour = 12.0 + day_length / 2.0

        sr_h = int(sunrise_hour)
        sr_m = int((sunrise_hour - sr_h) * 60)
        ss_h = int(sunset_hour)
        ss_m = int((sunset_hour - ss_h) * 60)

        sunrise_str = f"~{sr_h:02d}:{sr_m:02d}"
        sunset_str = f"~{ss_h:02d}:{ss_m:02d}"

        return sunrise_str, sunset_str

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("info_title", lang)))
        self._update_info()

    def on_theme_changed(self):
        pass

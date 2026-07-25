from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
)
from PyQt6.QtCore import QTimer, Qt
from datetime import datetime

from config import Config
from i18n import tr
from widgets.analog_clock import AnalogClock


class ClockPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._setup_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_time)
        self._timer.start(1000)
        self._update_time()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(32, 32, 32, 32)
        main_layout.setSpacing(32)

        # Left side — analog clock
        self.analog_clock = AnalogClock()
        self.analog_clock.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self.analog_clock.setMinimumSize(250, 250)

        # Right side — digital clock + date
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.setSpacing(12)

        self.time_label = QLabel()
        self.time_label.setObjectName("ClockLabel")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.seconds_label = QLabel()
        self.seconds_label.setObjectName("MediumDisplay")
        self.seconds_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.ampm_label = QLabel()
        self.ampm_label.setObjectName("Subtitle")
        self.ampm_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.date_label = QLabel()
        self.date_label.setObjectName("DateLabel")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.day_label = QLabel()
        self.day_label.setObjectName("Subtitle")
        self.day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        right_layout.addStretch()
        right_layout.addWidget(self.time_label)
        right_layout.addWidget(self.seconds_label)
        right_layout.addWidget(self.ampm_label)
        right_layout.addSpacing(16)
        right_layout.addWidget(self.date_label)
        right_layout.addWidget(self.day_label)
        right_layout.addStretch()

        main_layout.addWidget(self.analog_clock, stretch=1)
        main_layout.addWidget(right_widget, stretch=1)

    def _update_time(self):
        now = datetime.now()
        lang = self.config.language
        fmt = self.config.time_format

        if fmt == "12h":
            hour = now.hour % 12
            if hour == 0:
                hour = 12
            self.time_label.setText(f"{hour:d}:{now.minute:02d}")
            self.ampm_label.setText("AM" if now.hour < 12 else "PM")
            self.ampm_label.setVisible(True)
        else:
            self.time_label.setText(f"{now.hour:02d}:{now.minute:02d}")
            self.ampm_label.setVisible(False)

        self.seconds_label.setText(f":{now.second:02d}")

        month_names = tr("month_names", lang)
        day_names = tr("day_names_en", lang)

        if isinstance(month_names, list) and isinstance(day_names, list):
            month_name = month_names[now.month - 1]
            day_name = day_names[now.weekday()]

            self.date_label.setText(f"{now.day} {month_name} {now.year}")
            self.day_label.setText(day_name)
        else:
            self.date_label.setText(now.strftime("%d %B %Y"))
            self.day_label.setText(now.strftime("%A"))

    def on_theme_changed(self):
        self.analog_clock.update()

    def on_language_changed(self):
        self._update_time()

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QSizePolicy, QFrame
)
from PyQt6.QtCore import QTimer, Qt, QElapsedTimer

from config import Config
from i18n import tr


class StopwatchPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()

        self._elapsed_timer = QElapsedTimer()
        self._update_timer = QTimer(self)
        self._update_timer.timeout.connect(self._update_display)
        self._additional_time = 0
        self._running = False
        self._lap_count = 0
        self._last_lap_time = 0

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 32, 40, 32)
        main_layout.setSpacing(16)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Title
        self.title_label = QLabel(tr("stopwatch", self.config.language))
        self.title_label.setObjectName("Title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.title_label)

        main_layout.addSpacing(8)

        # Time display
        self.display = QLabel("00:00:00.00")
        self.display.setObjectName("BigDisplay")
        self.display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.display)

        main_layout.addSpacing(16)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.start_btn = QPushButton(tr("start", self.config.language))
        self.start_btn.setObjectName("AccentBtn")
        self.start_btn.setFixedSize(130, 44)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self._toggle_stopwatch)

        self.lap_btn = QPushButton(tr("lap", self.config.language))
        self.lap_btn.setFixedSize(130, 44)
        self.lap_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lap_btn.clicked.connect(self._record_lap)
        self.lap_btn.setEnabled(False)

        self.reset_btn = QPushButton(tr("reset", self.config.language))
        self.reset_btn.setObjectName("DangerBtn")
        self.reset_btn.setFixedSize(130, 44)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_stopwatch)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.lap_btn)
        btn_layout.addWidget(self.reset_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addSpacing(16)

        # Laps section
        self.laps_header = QLabel(f"{tr('lap', self.config.language)}s")
        self.laps_header.setObjectName("SectionHeader")
        self.laps_header.setVisible(False)
        main_layout.addWidget(self.laps_header)

        self.laps_list = QListWidget()
        self.laps_list.setVisible(False)
        self.laps_list.setMinimumHeight(150)
        self.laps_list.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        main_layout.addWidget(self.laps_list)

    def _toggle_stopwatch(self):
        lang = self.config.language
        if not self._running:
            self._elapsed_timer.start()
            self._update_timer.start(16)  # ~60fps
            self._running = True
            self.start_btn.setText(str(tr("pause", lang)))
            self.lap_btn.setEnabled(True)
        else:
            self._additional_time += self._elapsed_timer.elapsed()
            self._update_timer.stop()
            self._running = False
            self.start_btn.setText(str(tr("resume", lang)))
            self.lap_btn.setEnabled(False)

    def _reset_stopwatch(self):
        lang = self.config.language
        self._update_timer.stop()
        self._running = False
        self._additional_time = 0
        self._lap_count = 0
        self._last_lap_time = 0
        self.display.setText("00:00:00.00")
        self.start_btn.setText(str(tr("start", lang)))
        self.lap_btn.setEnabled(False)
        self.laps_list.clear()
        self.laps_list.setVisible(False)
        self.laps_header.setVisible(False)

    def _record_lap(self):
        if not self._running:
            return

        lang = self.config.language
        total_ms = self._additional_time + self._elapsed_timer.elapsed()
        lap_ms = total_ms - self._last_lap_time
        self._last_lap_time = total_ms
        self._lap_count += 1

        total_str = self._format_time(total_ms)
        lap_str = self._format_time(lap_ms)

        lap_text = (
            f"  {tr('lap', lang)} {self._lap_count}    "
            f"|    {total_str}    "
            f"|    +{lap_str}"
        )

        item = QListWidgetItem(lap_text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
        self.laps_list.insertItem(0, item)

        self.laps_list.setVisible(True)
        self.laps_header.setVisible(True)

    def _update_display(self):
        total_ms = self._additional_time + self._elapsed_timer.elapsed()
        self.display.setText(self._format_time(total_ms))

    @staticmethod
    def _format_time(ms: int) -> str:
        centiseconds = (ms % 1000) // 10
        seconds = (ms // 1000) % 60
        minutes = (ms // 60000) % 60
        hours = ms // 3600000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{centiseconds:02d}"

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("stopwatch", lang)))
        self.laps_header.setText(f"{tr('lap', lang)}s")

        if self._running:
            self.start_btn.setText(str(tr("pause", lang)))
        elif self._additional_time > 0:
            self.start_btn.setText(str(tr("resume", lang)))
        else:
            self.start_btn.setText(str(tr("start", lang)))

        self.lap_btn.setText(str(tr("lap", lang)))
        self.reset_btn.setText(str(tr("reset", lang)))

    def on_theme_changed(self):
        pass

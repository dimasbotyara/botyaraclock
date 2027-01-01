from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QIntValidator

from config import APP_NAME, Config
from i18n import tr
from time_utils import duration_seconds, format_hms
from widgets.circular_progress import CircularProgress

try:
    from plyer import notification as plyer_notification
except ImportError:
    plyer_notification = None


class TimerPage(QWidget):
    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._main_window = main_window

        self._total_seconds = 0
        self._time_left = 0
        self._running = False
        self._finished = False

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 24, 40, 24)
        main_layout.setSpacing(16)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Title
        self.title_label = QLabel(tr("timer", self.config.language))
        self.title_label.setObjectName("Title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Circular progress
        self.progress = CircularProgress()
        self.progress.setFixedSize(280, 280)
        self.progress.max_value = 1.0
        self.progress.value = 0.0
        self.progress.text = "00:00:00"
        main_layout.addWidget(self.progress, alignment=Qt.AlignmentFlag.AlignCenter)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_label)

        # Input area
        self.input_container = QWidget()
        input_layout = QHBoxLayout(self.input_container)
        input_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        input_layout.setSpacing(8)

        lang = self.config.language

        self.h_input = QLineEdit()
        self.h_input.setPlaceholderText(str(tr("hh", lang)))
        self.h_input.setFixedWidth(70)
        self.h_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.h_input.setMaxLength(2)
        self.h_input.setValidator(QIntValidator(0, 99, self))

        sep1 = QLabel(":")
        sep1.setObjectName("MediumDisplay")

        self.m_input = QLineEdit()
        self.m_input.setPlaceholderText(str(tr("mm", lang)))
        self.m_input.setFixedWidth(70)
        self.m_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.m_input.setMaxLength(2)
        self.m_input.setValidator(QIntValidator(0, 59, self))

        sep2 = QLabel(":")
        sep2.setObjectName("MediumDisplay")

        self.s_input = QLineEdit()
        self.s_input.setPlaceholderText(str(tr("ss", lang)))
        self.s_input.setFixedWidth(70)
        self.s_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.s_input.setMaxLength(2)
        self.s_input.setValidator(QIntValidator(0, 59, self))

        input_layout.addWidget(self.h_input)
        input_layout.addWidget(sep1)
        input_layout.addWidget(self.m_input)
        input_layout.addWidget(sep2)
        input_layout.addWidget(self.s_input)

        main_layout.addWidget(self.input_container)

        # Presets
        self.presets_label = QLabel(tr("presets", self.config.language))
        self.presets_label.setObjectName("CardTitle")
        self.presets_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.presets_label)

        presets_layout = QHBoxLayout()
        presets_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        presets_layout.setSpacing(8)

        preset_values = [
            ("1_min", 60),
            ("5_min", 300),
            ("10_min", 600),
            ("15_min", 900),
            ("30_min", 1800),
            ("60_min", 3600),
        ]

        self._preset_buttons: list[tuple[QPushButton, str]] = []
        for label_key, seconds in preset_values:
            btn = QPushButton(str(tr(label_key, self.config.language)))
            btn.setObjectName("PresetBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(36)
            btn.clicked.connect(
                lambda checked, secs=seconds: self._set_preset(secs)
            )
            self._preset_buttons.append((btn, label_key))
            presets_layout.addWidget(btn)

        main_layout.addLayout(presets_layout)

        main_layout.addSpacing(8)

        # Control buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.start_btn = QPushButton(tr("start", self.config.language))
        self.start_btn.setObjectName("AccentBtn")
        self.start_btn.setFixedSize(130, 44)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self._toggle_timer)

        self.reset_btn = QPushButton(tr("reset", self.config.language))
        self.reset_btn.setObjectName("DangerBtn")
        self.reset_btn.setFixedSize(130, 44)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_timer)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.reset_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addStretch()

    def _set_preset(self, seconds: int):
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        self.h_input.setText(str(h) if h > 0 else "")
        self.m_input.setText(str(m) if m > 0 else "")
        self.s_input.setText(str(s) if s > 0 else "")

    def _set_presets_enabled(self, enabled: bool):
        for btn, _label_key in self._preset_buttons:
            btn.setEnabled(enabled)

    def _toggle_timer(self):
        lang = self.config.language
        if self._finished:
            self._reset_timer()
            return

        if not self._running:
            if self._time_left == 0:
                try:
                    self._total_seconds = duration_seconds(
                        self.h_input.text(),
                        self.m_input.text(),
                        self.s_input.text(),
                    )
                except (TypeError, ValueError):
                    # Validators normally prevent this, but never crash on
                    # programmatic/pasted invalid input.
                    return
                self._time_left = self._total_seconds

            if self._time_left > 0:
                self._running = True
                self._finished = False
                self.start_btn.setText(str(tr("pause", lang)))
                self.status_label.setText("")
                self.input_container.setVisible(False)
                self._set_presets_enabled(False)
                self._timer.start(1000)

                if self._main_window:
                    self._main_window.set_has_active_timer(True)
        else:
            self._running = False
            self.start_btn.setText(str(tr("resume", lang)))
            self._timer.stop()

            if self._main_window:
                self._main_window.set_has_active_timer(False)

    def _reset_timer(self):
        lang = self.config.language
        self._running = False
        self._finished = False
        self._timer.stop()
        self._time_left = 0
        self._total_seconds = 0
        self.progress.value = 0.0
        self.progress.text = "00:00:00"
        self.progress.sub_text = ""
        self.status_label.setText("")
        self.start_btn.setText(str(tr("start", lang)))
        self.input_container.setVisible(True)
        self._set_presets_enabled(True)
        self.h_input.clear()
        self.m_input.clear()
        self.s_input.clear()

        if self._main_window:
            self._main_window.set_has_active_timer(False)

    def _tick(self):
        if self._time_left > 0:
            self._time_left -= 1

        self.progress.text = format_hms(self._time_left)

        if self._total_seconds > 0:
            elapsed = self._total_seconds - self._time_left
            self.progress.value = elapsed / self._total_seconds
        else:
            self.progress.value = 0.0

        self.progress.update()

        if self._time_left <= 0:
            # Finish on the tick that reaches zero instead of one second
            # later (the previous else-branch delayed completion by 1s).
            self._timer_finished()

    def _timer_finished(self):
        lang = self.config.language
        self._timer.stop()
        self._running = False
        self._finished = True
        self.progress.value = 1.0
        self.progress.text = "00:00:00"
        self.progress.sub_text = ""
        self.status_label.setText(str(tr("timer_finished", lang)))
        self.start_btn.setText(str(tr("reset", lang)))
        self.progress.update()

        if self._main_window:
            self._main_window.set_has_active_timer(False)

        self._send_notification()

    def _send_notification(self):
        lang = self.config.language
        title = str(tr("app_title", lang))
        message = str(tr("timer_finished", lang))

        if plyer_notification:
            try:
                plyer_notification.notify(
                    title=title,
                    message=message,
                    app_name=APP_NAME,
                    timeout=10,
                )
            except Exception:
                pass
        else:
            # Fallback: try system command on Linux
            import subprocess
            import shutil
            if shutil.which("notify-send"):
                try:
                    subprocess.Popen(
                        ["notify-send", title, message],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception:
                    pass

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("timer", lang)))
        self.presets_label.setText(str(tr("presets", lang)))
        for btn, label_key in self._preset_buttons:
            btn.setText(str(tr(label_key, lang)))
        self.h_input.setPlaceholderText(str(tr("hh", lang)))
        self.m_input.setPlaceholderText(str(tr("mm", lang)))
        self.s_input.setPlaceholderText(str(tr("ss", lang)))

        if self._finished:
            self.start_btn.setText(str(tr("reset", lang)))
            self.status_label.setText(str(tr("timer_finished", lang)))
        elif self._running:
            self.start_btn.setText(str(tr("pause", lang)))
        elif self._time_left > 0:
            self.start_btn.setText(str(tr("resume", lang)))
        else:
            self.start_btn.setText(str(tr("start", lang)))

        self.reset_btn.setText(str(tr("reset", lang)))

    def on_theme_changed(self):
        self.progress.update()

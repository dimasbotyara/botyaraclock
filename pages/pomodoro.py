from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame
)
from PyQt6.QtCore import QTimer, Qt

from config import APP_NAME, Config
from i18n import tr
from widgets.circular_progress import CircularProgress

try:
    from plyer import notification as plyer_notification
except ImportError:
    plyer_notification = None


class PomodoroState:
    IDLE = "idle"
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class PomodoroPage(QWidget):
    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._main_window = main_window

        self._state = PomodoroState.IDLE
        self._running = False
        self._time_left = 0
        self._total_time = 0
        self._sessions_completed = 0
        self._current_session = 1

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

        self._setup_ui()
        self._update_state_display()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 24, 40, 24)
        main_layout.setSpacing(16)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Title
        self.title_label = QLabel(tr("pomodoro", self.config.language))
        self.title_label.setObjectName("Title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Circular progress
        self.progress = CircularProgress()
        self.progress.setFixedSize(280, 280)
        self.progress.max_value = 1.0
        self.progress.value = 0.0
        main_layout.addWidget(
            self.progress, alignment=Qt.AlignmentFlag.AlignCenter
        )

        # State label
        self.state_label = QLabel()
        self.state_label.setObjectName("StatusLabel")
        self.state_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.state_label)

        # Session info
        self.session_label = QLabel()
        self.session_label.setObjectName("Subtitle")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.session_label)

        main_layout.addSpacing(8)

        # Session indicators (dots showing completed sessions)
        self.dots_container = QWidget()
        self.dots_layout = QHBoxLayout(self.dots_container)
        self.dots_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dots_layout.setSpacing(12)
        self._session_dots = []
        self._rebuild_session_dots()
        main_layout.addWidget(self.dots_container)

        main_layout.addSpacing(16)

        # Control buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.start_btn = QPushButton(tr("start", self.config.language))
        self.start_btn.setObjectName("AccentBtn")
        self.start_btn.setFixedSize(140, 48)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self._toggle_pomodoro)

        self.skip_btn = QPushButton(tr("skip", self.config.language))
        self.skip_btn.setFixedSize(140, 48)
        self.skip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.skip_btn.clicked.connect(self._skip_phase)

        self.reset_btn = QPushButton(tr("reset", self.config.language))
        self.reset_btn.setObjectName("DangerBtn")
        self.reset_btn.setFixedSize(140, 48)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_pomodoro)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.skip_btn)
        btn_layout.addWidget(self.reset_btn)
        main_layout.addLayout(btn_layout)

        main_layout.addSpacing(16)

        # Info cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)
        cards_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.work_card = self._make_info_card(
            tr("work_session", self.config.language),
            f"{self.config.pomodoro_work} min"
        )
        self.short_card = self._make_info_card(
            tr("short_break", self.config.language),
            f"{self.config.pomodoro_short_break} min"
        )
        self.long_card = self._make_info_card(
            tr("long_break", self.config.language),
            f"{self.config.pomodoro_long_break} min"
        )

        cards_layout.addWidget(self.work_card["frame"])
        cards_layout.addWidget(self.short_card["frame"])
        cards_layout.addWidget(self.long_card["frame"])
        main_layout.addLayout(cards_layout)

        main_layout.addStretch()

    def _make_info_card(self, title: str, value: str) -> dict:
        frame = QFrame()
        frame.setObjectName("InfoCard")
        frame.setFixedSize(160, 80)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        title_label = QLabel(str(title))
        title_label.setObjectName("CardTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        value_label = QLabel(str(value))
        value_label.setObjectName("CardValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return {
            "frame": frame,
            "title_label": title_label,
            "value_label": value_label,
        }

    def _sessions_before_long(self) -> int:
        """Sessions per long break, guarded against a corrupted 0/negative."""

        try:
            value = int(self.config.pomodoro_sessions_before_long)
        except (TypeError, ValueError):
            return 1
        return max(1, value)

    def _set_main_window_active(self, active: bool):
        if self._main_window is not None:
            self._main_window.set_has_active_timer(active, "pomodoro")

    def _rebuild_session_dots(self):
        # Clear existing dots
        for dot in self._session_dots:
            self.dots_layout.removeWidget(dot)
            dot.deleteLater()
        self._session_dots.clear()

        total_before_long = self._sessions_before_long()

        # During the long break all dots are filled (completed % total
        # would otherwise misleadingly drop back to zero).
        if self._state == PomodoroState.LONG_BREAK:
            filled = total_before_long
        else:
            filled = self._sessions_completed % total_before_long

        for i in range(total_before_long):
            dot = QFrame()
            dot.setFixedSize(16, 16)
            if i < filled:
                dot.setStyleSheet(
                    f"background-color: {self._get_accent_color()}; "
                    f"border-radius: 8px;"
                )
            else:
                dot.setStyleSheet(
                    f"background-color: transparent; "
                    f"border: 2px solid {self._get_border_color()}; "
                    f"border-radius: 8px;"
                )
            self.dots_layout.addWidget(dot)
            self._session_dots.append(dot)

    def _get_accent_color(self) -> str:
        from themes import get_theme
        theme = get_theme(self.config.theme)
        return theme["accent"]

    def _get_border_color(self) -> str:
        from themes import get_theme
        theme = get_theme(self.config.theme)
        return theme["border"]

    def _update_state_display(self):
        lang = self.config.language

        if self._state == PomodoroState.IDLE:
            work_minutes = self.config.pomodoro_work
            self._total_time = work_minutes * 60
            self._time_left = self._total_time
            self.state_label.setText(str(tr("work_session", lang)))
            self.progress.sub_text = str(tr("work_session", lang))
        elif self._state == PomodoroState.WORK:
            self.state_label.setText(str(tr("work_session", lang)))
            self.progress.sub_text = str(tr("work_session", lang))
        elif self._state == PomodoroState.SHORT_BREAK:
            self.state_label.setText(str(tr("short_break", lang)))
            self.progress.sub_text = str(tr("short_break", lang))
        elif self._state == PomodoroState.LONG_BREAK:
            self.state_label.setText(str(tr("long_break", lang)))
            self.progress.sub_text = str(tr("long_break", lang))

        self.session_label.setText(
            f"{tr('session', lang)} {self._current_session} | "
            f"{tr('sessions_completed', lang)}: {self._sessions_completed}"
        )

        self._update_time_display()
        self._rebuild_session_dots()

    def _update_time_display(self):
        m = self._time_left // 60
        s = self._time_left % 60
        self.progress.text = f"{m:02d}:{s:02d}"

        if self._total_time > 0:
            elapsed = self._total_time - self._time_left
            self.progress.value = elapsed / self._total_time
        else:
            self.progress.value = 0.0

        self.progress.update()

    def _toggle_pomodoro(self):
        lang = self.config.language

        if not self._running:
            if self._state == PomodoroState.IDLE:
                self._state = PomodoroState.WORK
                self._total_time = self.config.pomodoro_work * 60
                self._time_left = self._total_time
                self._update_state_display()

            self._running = True
            self.start_btn.setText(str(tr("pause", lang)))
            self._timer.start(1000)
            self._set_main_window_active(True)
        else:
            self._running = False
            self.start_btn.setText(str(tr("resume", lang)))
            self._timer.stop()
            self._set_main_window_active(False)

    def _skip_phase(self):
        if self._state == PomodoroState.IDLE:
            # Nothing is running yet -- skipping must not count a phantom
            # completed session or jump into a break.
            return
        self._timer.stop()
        self._running = False
        self._phase_completed()

    def _reset_pomodoro(self):
        lang = self.config.language
        self._timer.stop()
        self._running = False
        self._set_main_window_active(False)
        self._state = PomodoroState.IDLE
        self._sessions_completed = 0
        self._current_session = 1
        self._time_left = 0
        self._total_time = 0
        self.progress.value = 0.0
        self.progress.text = "00:00"
        self.progress.sub_text = ""
        self.start_btn.setText(str(tr("start", lang)))
        self._update_state_display()

    def _tick(self):
        if self._time_left > 0:
            self._time_left -= 1
            self._update_time_display()

        if self._time_left <= 0:
            self._timer.stop()
            self._running = False
            self._phase_completed(auto_start=True)

    def _phase_completed(self, auto_start: bool = False):
        lang = self.config.language
        total_before_long = self._sessions_before_long()

        if self._state == PomodoroState.WORK or self._state == PomodoroState.IDLE:
            self._sessions_completed += 1

            if self._sessions_completed % total_before_long == 0:
                self._state = PomodoroState.LONG_BREAK
                self._total_time = self.config.pomodoro_long_break * 60
            else:
                self._state = PomodoroState.SHORT_BREAK
                self._total_time = self.config.pomodoro_short_break * 60

            self._time_left = self._total_time
        elif self._state in (PomodoroState.SHORT_BREAK, PomodoroState.LONG_BREAK):
            self._state = PomodoroState.WORK
            self._current_session += 1
            self._total_time = self.config.pomodoro_work * 60
            self._time_left = self._total_time

        self._update_state_display()
        self._send_notification()

        if auto_start:
            # Automatic phase transition (as documented): a naturally
            # finished phase immediately starts the next one.  Manual
            # skip/reset leave the next phase paused for the user.
            self._running = True
            self.start_btn.setText(str(tr("pause", lang)))
            self._timer.start(1000)
            self._set_main_window_active(True)
        else:
            self.start_btn.setText(str(tr("start", lang)))
            self._set_main_window_active(False)

    def _send_notification(self):
        lang = self.config.language
        title = str(tr("app_title", lang))

        if self._state == PomodoroState.WORK:
            message = str(tr("work_session", lang))
        elif self._state == PomodoroState.SHORT_BREAK:
            message = str(tr("short_break", lang))
        elif self._state == PomodoroState.LONG_BREAK:
            message = str(tr("long_break", lang))
        else:
            message = "Pomodoro"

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
        self.title_label.setText(str(tr("pomodoro", lang)))
        self.skip_btn.setText(str(tr("skip", lang)))
        self.reset_btn.setText(str(tr("reset", lang)))

        self.work_card["title_label"].setText(str(tr("work_session", lang)))
        self.work_card["value_label"].setText(f"{self.config.pomodoro_work} min")
        self.short_card["title_label"].setText(str(tr("short_break", lang)))
        self.short_card["value_label"].setText(f"{self.config.pomodoro_short_break} min")
        self.long_card["title_label"].setText(str(tr("long_break", lang)))
        self.long_card["value_label"].setText(f"{self.config.pomodoro_long_break} min")

        if self._running:
            self.start_btn.setText(str(tr("pause", lang)))
        elif (
            self._state != PomodoroState.IDLE
            and self._total_time > 0
            and self._time_left < self._total_time
        ):
            # Paused mid-phase: offer resume, not a fresh start.
            self.start_btn.setText(str(tr("resume", lang)))
        else:
            self.start_btn.setText(str(tr("start", lang)))

        self._update_state_display()

    def on_theme_changed(self):
        self.progress.update()
        self._rebuild_session_dots()

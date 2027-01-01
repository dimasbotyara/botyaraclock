import uuid
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTimeEdit, QLineEdit,
    QComboBox, QCheckBox, QDialog, QDialogButtonBox, QMessageBox
)
from PyQt6.QtCore import QTimer, Qt, QTime

from config import APP_NAME, Config
from i18n import tr
from time_utils import parse_hhmm, start_second_aligned_timer

try:
    from plyer import notification as plyer_notification
except ImportError:
    plyer_notification = None


class AlarmDialog(QDialog):
    """Dialog for creating / editing an alarm."""

    def __init__(self, config: Config, alarm_data: dict = None, parent=None):
        super().__init__(parent)
        self.config = config
        self._alarm_data = alarm_data
        lang = config.language

        self.setWindowTitle(str(tr("add_alarm", lang)))
        self.setMinimumWidth(400)
        self.setModal(True)

        self._setup_ui()

        if alarm_data:
            self._load_alarm(alarm_data)

    def _setup_ui(self):
        lang = self.config.language
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # Time picker
        time_label = QLabel(str(tr("time", lang)))
        time_label.setObjectName("SectionHeader")
        layout.addWidget(time_label)

        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm")
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setFixedHeight(48)
        self.time_edit.setStyleSheet("font-size: 24px;")
        layout.addWidget(self.time_edit)

        # Label input
        label_label = QLabel(str(tr("label", lang)))
        label_label.setObjectName("SectionHeader")
        layout.addWidget(label_label)

        self.label_input = QLineEdit()
        self.label_input.setPlaceholderText(str(tr("alarm_label_placeholder", lang)))
        self.label_input.setFixedHeight(40)
        layout.addWidget(self.label_input)

        # Repeat mode
        repeat_label = QLabel(str(tr("repeat", lang)))
        repeat_label.setObjectName("SectionHeader")
        layout.addWidget(repeat_label)

        self.repeat_combo = QComboBox()
        self.repeat_combo.addItem(str(tr("once", lang)), "once")
        self.repeat_combo.addItem(str(tr("daily", lang)), "daily")
        self.repeat_combo.addItem(str(tr("weekdays", lang)), "weekdays")
        self.repeat_combo.addItem(str(tr("weekends", lang)), "weekends")
        self.repeat_combo.addItem(str(tr("custom", lang)), "custom")
        self.repeat_combo.currentIndexChanged.connect(self._on_repeat_changed)
        self.repeat_combo.setFixedHeight(40)
        layout.addWidget(self.repeat_combo)

        # Custom days
        self.days_container = QWidget()
        days_layout = QHBoxLayout(self.days_container)
        days_layout.setContentsMargins(0, 0, 0, 0)
        days_layout.setSpacing(6)

        day_keys = [
            "monday", "tuesday", "wednesday", "thursday",
            "friday", "saturday", "sunday"
        ]
        self.day_checkboxes = {}

        for dk in day_keys:
            cb = QCheckBox(str(tr(dk, lang)))
            cb.setFixedHeight(32)
            days_layout.addWidget(cb)
            self.day_checkboxes[dk] = cb

        self.days_container.setVisible(False)
        layout.addWidget(self.days_container)

        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def _on_repeat_changed(self, index: int):
        mode = self.repeat_combo.currentData()
        self.days_container.setVisible(mode == "custom")

    def _load_alarm(self, data: dict):
        parsed = parse_hhmm(data.get("time"))
        h, m = parsed if parsed is not None else (8, 0)
        self.time_edit.setTime(QTime(h, m))

        self.label_input.setText(data.get("label", ""))

        repeat = data.get("repeat", "once")
        for i in range(self.repeat_combo.count()):
            if self.repeat_combo.itemData(i) == repeat:
                self.repeat_combo.setCurrentIndex(i)
                break

        custom_days = data.get("custom_days", [])
        for dk, cb in self.day_checkboxes.items():
            cb.setChecked(dk in custom_days)

    def accept(self):
        # A "custom" alarm without any selected day would never fire;
        # refuse to save it instead of silently creating a dead alarm.
        if self.repeat_combo.currentData() == "custom" and not any(
            cb.isChecked() for cb in self.day_checkboxes.values()
        ):
            lang = self.config.language
            from themes import build_stylesheet

            message = QMessageBox(self)
            message.setWindowTitle(str(tr("add_alarm", lang)))
            message.setText(str(tr("select_at_least_one_day", lang)))
            message.setIcon(QMessageBox.Icon.Warning)
            message.setStyleSheet(build_stylesheet(self.config.theme))
            message.exec()
            return
        super().accept()

    def get_alarm_data(self) -> dict:
        time = self.time_edit.time()
        repeat = self.repeat_combo.currentData()

        custom_days = []
        if repeat == "custom":
            for dk, cb in self.day_checkboxes.items():
                if cb.isChecked():
                    custom_days.append(dk)

        return {
            "id": self._alarm_data.get("id", str(uuid.uuid4())) if self._alarm_data else str(uuid.uuid4()),
            "time": f"{time.hour():02d}:{time.minute():02d}",
            "label": self.label_input.text().strip(),
            "repeat": repeat,
            "custom_days": custom_days,
            "enabled": self._alarm_data.get("enabled", True) if self._alarm_data else True,
        }


class AlarmCard(QFrame):
    """Single alarm display card."""

    def __init__(self, alarm_data: dict, config: Config, parent=None):
        super().__init__(parent)
        self.config = config
        self.alarm_data = alarm_data
        self.setObjectName("Card")
        self.setFixedHeight(90)

        self._setup_ui()

    def _setup_ui(self):
        lang = self.config.language
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Left side — time and label
        left = QVBoxLayout()
        left.setSpacing(4)

        time_str = self.alarm_data.get("time", "08:00")
        fmt = self.config.time_format
        parsed = parse_hhmm(time_str)
        if fmt == "12h" and parsed is not None:
            h, m = parsed
            ampm = "AM" if h < 12 else "PM"
            display_h = h % 12
            if display_h == 0:
                display_h = 12
            time_display = f"{display_h}:{m:02d} {ampm}"
        else:
            time_display = time_str if isinstance(time_str, str) else str(time_str)

        time_label = QLabel(time_display)
        time_label.setStyleSheet("font-size: 28px; font-weight: bold;")
        left.addWidget(time_label)

        alarm_label = self.alarm_data.get("label", "")
        repeat = self.alarm_data.get("repeat", "once")

        if alarm_label:
            info_text = alarm_label
        else:
            info_text = str(tr(repeat, lang))

        info_label = QLabel(info_text)
        info_label.setObjectName("CardTitle")
        left.addWidget(info_label)

        layout.addLayout(left, stretch=1)

        # Right side — toggle and delete
        right = QHBoxLayout()
        right.setSpacing(8)

        self.toggle_cb = QCheckBox()
        self.toggle_cb.setObjectName("Switch")
        self.toggle_cb.setChecked(self.alarm_data.get("enabled", True))
        right.addWidget(self.toggle_cb)

        self.delete_btn = QPushButton(str(tr("delete", lang)))
        self.delete_btn.setObjectName("DangerBtn")
        self.delete_btn.setFixedSize(80, 36)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        right.addWidget(self.delete_btn)

        layout.addLayout(right)


class AlarmsPage(QWidget):
    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._main_window = main_window
        self._alarm_cards: list[AlarmCard] = []
        self._ringing_alarm_id = None

        self._check_timer = start_second_aligned_timer(self, self._check_alarms)

        self._ring_timer = QTimer(self)
        self._ring_timer.timeout.connect(self._ring_tick)
        self._ring_active = False

        self._last_triggered: dict[str, str] = {}

        self._setup_ui()
        self._load_alarms()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 24, 32, 24)
        main_layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()

        self.title_label = QLabel(tr("alarms", self.config.language))
        self.title_label.setObjectName("Title")
        header_layout.addWidget(self.title_label)

        header_layout.addStretch()

        self.add_btn = QPushButton(f"+ {tr('add_alarm', self.config.language)}")
        self.add_btn.setObjectName("AccentBtn")
        self.add_btn.setFixedHeight(40)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(self._add_alarm)
        header_layout.addWidget(self.add_btn)

        main_layout.addLayout(header_layout)

        # Ringing banner (hidden by default)
        self.ring_banner = QFrame()
        self.ring_banner.setObjectName("Card")
        self.ring_banner.setStyleSheet(
            "QFrame#Card { border: 2px solid #ff5555; }"
        )
        self.ring_banner.setVisible(False)

        ring_layout = QHBoxLayout(self.ring_banner)
        ring_layout.setContentsMargins(16, 12, 16, 12)

        self.ring_label = QLabel()
        self.ring_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        ring_layout.addWidget(self.ring_label, stretch=1)

        self.dismiss_btn = QPushButton(tr("dismiss", self.config.language))
        self.dismiss_btn.setObjectName("DangerBtn")
        self.dismiss_btn.setFixedSize(120, 40)
        self.dismiss_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dismiss_btn.clicked.connect(self._dismiss_alarm)
        ring_layout.addWidget(self.dismiss_btn)

        main_layout.addWidget(self.ring_banner)

        # Scroll area for alarm cards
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

        # Empty state
        self.empty_label = QLabel(tr("no_alarms", self.config.language))
        self.empty_label.setObjectName("Subtitle")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_layout.addWidget(self.empty_label)

    def _load_alarms(self):
        # Clear existing cards
        for card in self._alarm_cards:
            self.scroll_layout.removeWidget(card)
            card.deleteLater()
        self._alarm_cards.clear()

        alarms = self.config.alarms

        if not alarms:
            self.empty_label.setVisible(True)
            return

        self.empty_label.setVisible(False)

        for alarm_data in alarms:
            self._create_alarm_card(alarm_data)

    def _create_alarm_card(self, alarm_data: dict):
        card = AlarmCard(alarm_data, self.config)
        alarm_id = alarm_data.get("id", "")
        card.toggle_cb.toggled.connect(
            lambda checked, aid=alarm_id: self._toggle_alarm(aid, checked)
        )
        card.delete_btn.clicked.connect(
            lambda checked, aid=alarm_id: self._delete_alarm(aid)
        )
        self._alarm_cards.append(card)
        self.scroll_layout.insertWidget(
            self.scroll_layout.count() - 1, card
        )

    def _add_alarm(self):
        dialog = AlarmDialog(self.config, parent=self)
        from themes import build_stylesheet
        dialog.setStyleSheet(build_stylesheet(self.config.theme))

        if dialog.exec() == QDialog.DialogCode.Accepted:
            alarm_data = dialog.get_alarm_data()
            alarms = self.config.alarms
            alarms.append(alarm_data)
            self.config.alarms = alarms
            self.config.save()
            self.empty_label.setVisible(False)
            self._create_alarm_card(alarm_data)

    def _toggle_alarm(self, alarm_id: str, enabled: bool):
        alarms = self.config.alarms
        for alarm in alarms:
            if alarm.get("id") == alarm_id:
                alarm["enabled"] = enabled
                break
        self.config.alarms = alarms
        self.config.save()

    def _delete_alarm(self, alarm_id: str):
        alarms = self.config.alarms
        alarms = [a for a in alarms if a.get("id") != alarm_id]
        self.config.alarms = alarms
        self.config.save()
        self._load_alarms()

    def _check_alarms(self):
        now = datetime.now()
        current_time_str = f"{now.hour:02d}:{now.minute:02d}"
        current_date_str = now.strftime("%Y-%m-%d")

        day_map = {
            0: "monday", 1: "tuesday", 2: "wednesday",
            3: "thursday", 4: "friday", 5: "saturday", 6: "sunday",
        }
        current_day = day_map[now.weekday()]

        # Iterate over a copy: triggering a one-time alarm rebuilds the
        # cards (and reloads labels) while we are looping.
        for alarm in list(self.config.alarms):
            if not isinstance(alarm, dict) or not alarm.get("enabled", True):
                continue

            if alarm.get("time") != current_time_str:
                continue

            alarm_id = alarm.get("id", "")
            trigger_key = f"{alarm_id}_{current_date_str}_{current_time_str}"

            if trigger_key in self._last_triggered:
                continue

            should_trigger = False
            repeat = alarm.get("repeat", "once")

            if repeat == "once":
                should_trigger = True
            elif repeat == "daily":
                should_trigger = True
            elif repeat == "weekdays":
                should_trigger = now.weekday() < 5
            elif repeat == "weekends":
                should_trigger = now.weekday() >= 5
            elif repeat == "custom":
                custom_days = alarm.get("custom_days", [])
                should_trigger = current_day in custom_days

            if should_trigger:
                self._last_triggered[trigger_key] = current_time_str
                self._trigger_alarm(alarm)

                if repeat == "once":
                    alarm["enabled"] = False
                    self.config.save()
                    self._load_alarms()

    def _trigger_alarm(self, alarm: dict):
        lang = self.config.language
        self._ringing_alarm_id = alarm.get("id", "")
        self._ring_active = True

        label = alarm.get("label", "")
        time_str = alarm.get("time", "")

        display_text = f"\u23f0 {tr('alarm_ringing', lang)}"
        if label:
            display_text += f" — {label}"
        display_text += f" [{time_str}]"

        self.ring_label.setText(display_text)
        self.ring_banner.setVisible(True)

        self._ring_timer.start(1000)

        if self._main_window:
            self._main_window.set_has_active_alarm(True)

        self._send_notification(alarm)

    def _ring_tick(self):
        if not self._ring_active:
            self._ring_timer.stop()
            return

        # Keep sending beep (platform bell)
        try:
            import sys
            sys.stdout.write("\a")
            sys.stdout.flush()
        except Exception:
            pass

    def _dismiss_alarm(self):
        self._ring_active = False
        self._ring_timer.stop()
        self._ringing_alarm_id = None
        self.ring_banner.setVisible(False)

        if self._main_window:
            self._main_window.set_has_active_alarm(False)

    def _send_notification(self, alarm: dict):
        lang = self.config.language
        title = str(tr("alarm_ringing", lang))
        label = alarm.get("label", "")
        message = label if label else alarm.get("time", "")

        if plyer_notification:
            try:
                plyer_notification.notify(
                    title=title,
                    message=message,
                    app_name=APP_NAME,
                    timeout=30,
                )
            except Exception:
                pass
        else:
            import subprocess
            import shutil
            if shutil.which("notify-send"):
                try:
                    subprocess.Popen(
                        ["notify-send", "-u", "critical", title, message],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception:
                    pass

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("alarms", lang)))
        self.add_btn.setText(f"+ {tr('add_alarm', lang)}")
        self.empty_label.setText(str(tr("no_alarms", lang)))
        self.dismiss_btn.setText(str(tr("dismiss", lang)))
        self._load_alarms()

    def on_theme_changed(self):
        self._load_alarms()

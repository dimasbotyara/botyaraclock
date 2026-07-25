from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame
from PyQt5.QtCore import QTimer, Qt
from datetime import datetime
import pytz

class WorldClockPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("Мировое время")
        title.setStyleSheet("font-size: 32px; font-weight: bold; margin-bottom: 20px;")
        self.layout.addWidget(title)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignTop)
        self.scroll.setWidget(self.scroll_content)
        
        self.layout.addWidget(self.scroll)

        self.timezones = [
            ("Местное время", "Local"),
            ("Лондон", "Europe/London"),
            ("Нью-Йорк", "America/New_York"),
            ("Токио", "Asia/Tokyo"),
            ("Москва", "Europe/Moscow"),
            ("Дубай", "Asia/Dubai")
        ]
        
        self.clock_labels = []
        self.init_clocks()

        timer = QTimer(self)
        timer.timeout.connect(self.update_clocks)
        timer.start(1000)

    def init_clocks(self):
        for name, tz_name in self.timezones:
            frame = QFrame()
            frame.setStyleSheet("background-color: #1e1e1e; border-radius: 10px; margin-bottom: 10px; padding: 15px;")
            frame_layout = QVBoxLayout(frame)
            
            name_label = QLabel(name)
            name_label.setStyleSheet("font-size: 18px; color: #b0b0b0;")
            
            time_label = QLabel()
            time_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #ffffff;")
            
            frame_layout.addWidget(name_label)
            frame_layout.addWidget(time_label)
            
            self.scroll_layout.addWidget(frame)
            self.clock_labels.append((time_label, tz_name))
        
        self.update_clocks()

    def update_clocks(self):
        for label, tz_name in self.clock_labels:
            if tz_name == "Local":
                now = datetime.now()
            else:
                tz = pytz.timezone(tz_name)
                now = datetime.now(tz)
            label.setText(now.strftime("%H:%M:%S"))

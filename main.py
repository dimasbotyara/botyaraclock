import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QStackedWidget, QLabel)
from PyQt5.QtCore import Qt, QTimer
from styles import STYLES
from widgets.clock_page import ClockPage
from widgets.timer_page import TimerPage
from widgets.stopwatch_page import StopwatchPage
from widgets.world_clock_page import WorldClockPage

class BotyaraClock(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BotyaraClock")
        self.resize(1000, 600)
        self.setStyleSheet(STYLES)

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 0)
        sidebar_layout.setSpacing(5)

        self.nav_buttons = []
        pages = [
            ("Часы", 0),
            ("Таймер", 1),
            ("Секундомер", 2),
            ("Мировое время", 3)
        ]

        for text, index in pages:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self.switch_page(idx))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # Content Area
        self.stack = QStackedWidget()
        self.stack.setObjectName("ContentArea")

        # Add Pages
        self.clock_page = ClockPage()
        self.timer_page = TimerPage()
        self.stopwatch_page = StopwatchPage()
        self.world_clock_page = WorldClockPage()

        self.stack.addWidget(self.clock_page)
        self.stack.addWidget(self.timer_page)
        self.stack.addWidget(self.stopwatch_page)
        self.stack.addWidget(self.world_clock_page)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stack)

        self.switch_page(0)

    def switch_page(self, index):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BotyaraClock()
    window.show()
    sys.exit(app.exec_())

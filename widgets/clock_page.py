from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import QTimer, QDateTime, Qt

class ClockPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.time_label = QLabel()
        self.time_label.setObjectName("ClockLabel")
        
        self.date_label = QLabel()
        self.date_label.setObjectName("DateLabel")
        self.date_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.time_label)
        layout.addWidget(self.date_label)

        timer = QTimer(self)
        timer.timeout.connect(self.update_time)
        timer.start(1000)

        self.update_time()

    def update_time(self):
        current = QDateTime.currentDateTime()
        self.time_label.setText(current.toString("HH:mm:ss"))
        self.date_label.setText(current.toString("dddd, d MMMM yyyy"))

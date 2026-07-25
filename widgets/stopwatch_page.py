from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget
from PyQt5.QtCore import QTimer, Qt, QElapsedTimer

class StopwatchPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setAlignment(Qt.AlignCenter)

        self.elapsed_timer = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_display)
        self.additional_time = 0
        self.running = False

        self.display = QLabel("00:00:00.00")
        self.display.setStyleSheet("font-size: 80px; font-weight: bold; margin-bottom: 20px;")
        self.layout.addWidget(self.display, alignment=Qt.AlignCenter)

        btn_layout = QHBoxLayout()
        self.start_btn = QPushButton("Старт")
        self.start_btn.setObjectName("ActionBtn")
        self.start_btn.clicked.connect(self.toggle_stopwatch)

        self.lap_btn = QPushButton("Круг")
        self.lap_btn.setObjectName("ActionBtn")
        self.lap_btn.setStyleSheet("background-color: #555;")
        self.lap_btn.clicked.connect(self.record_lap)

        self.reset_btn = QPushButton("Сброс")
        self.reset_btn.setObjectName("ResetBtn")
        self.reset_btn.clicked.connect(self.reset_stopwatch)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.lap_btn)
        btn_layout.addWidget(self.reset_btn)
        self.layout.addLayout(btn_layout)

        self.laps_list = QListWidget()
        self.laps_list.setStyleSheet("background: transparent; border: 1px solid #333; border-radius: 5px; color: white; font-size: 16px;")
        self.layout.addWidget(self.laps_list)

    def toggle_stopwatch(self):
        if not self.running:
            self.elapsed_timer.start()
            self.timer.start(10)
            self.running = True
            self.start_btn.setText("Пауза")
        else:
            self.additional_time += self.elapsed_timer.elapsed()
            self.timer.stop()
            self.running = False
            self.start_btn.setText("Старт")

    def reset_stopwatch(self):
        self.timer.stop()
        self.running = False
        self.additional_time = 0
        self.display.setText("00:00:00.00")
        self.start_btn.setText("Старт")
        self.laps_list.clear()

    def record_lap(self):
        if self.running:
            self.laps_list.insertItem(0, f"Круг {self.laps_list.count() + 1}: {self.display.text()}")

    def update_display(self):
        total_ms = self.additional_time + self.elapsed_timer.elapsed()
        ms = (total_ms % 1000) // 10
        s = (total_ms // 1000) % 60
        m = (total_ms // 60000) % 60
        h = (total_ms // 3600000)
        self.display.setText(f"{h:02}:{m:02}:{s:02}.{ms:02}")

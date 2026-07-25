from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit
from PyQt5.QtCore import QTimer, Qt

class TimerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setAlignment(Qt.AlignCenter)
        self.layout.setSpacing(20)

        self.time_left = 0
        self.running = False

        self.display = QLabel("00:00:00")
        self.display.setStyleSheet("font-size: 80px; font-weight: bold;")
        self.layout.addWidget(self.display, alignment=Qt.AlignCenter)

        input_layout = QHBoxLayout()
        self.h_input = QLineEdit()
        self.h_input.setPlaceholderText("ЧЧ")
        self.m_input = QLineEdit()
        self.m_input.setPlaceholderText("ММ")
        self.s_input = QLineEdit()
        self.s_input.setPlaceholderText("СС")

        for inp in [self.h_input, self.m_input, self.s_input]:
            inp.setFixedWidth(60)
            input_layout.addWidget(inp)

        self.layout.addLayout(input_layout)

        btn_layout = QHBoxLayout()
        self.start_btn = QPushButton("Старт")
        self.start_btn.setObjectName("ActionBtn")
        self.start_btn.clicked.connect(self.toggle_timer)
        
        self.reset_btn = QPushButton("Сброс")
        self.reset_btn.setObjectName("ResetBtn")
        self.reset_btn.clicked.connect(self.reset_timer)

        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.reset_btn)
        self.layout.addLayout(btn_layout)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)

    def toggle_timer(self):
        if not self.running:
            if self.time_left == 0:
                h = int(self.h_input.text() or 0)
                m = int(self.m_input.text() or 0)
                s = int(self.s_input.text() or 0)
                self.time_left = h * 3600 + m * 60 + s
            
            if self.time_left > 0:
                self.running = True
                self.start_btn.setText("Пауза")
                self.timer.start(1000)
        else:
            self.running = False
            self.start_btn.setText("Старт")
            self.timer.stop()

    def reset_timer(self):
        self.running = False
        self.timer.stop()
        self.time_left = 0
        self.display.setText("00:00:00")
        self.start_btn.setText("Старт")
        self.h_input.clear()
        self.m_input.clear()
        self.s_input.clear()

    def tick(self):
        if self.time_left > 0:
            self.time_left -= 1
            h = self.time_left // 3600
            m = (self.time_left % 3600) // 60
            s = self.time_left % 60
            self.display.setText(f"{h:02}:{m:02}:{s:02}")
        else:
            self.reset_timer()
            # Можно добавить звуковой сигнал или уведомление

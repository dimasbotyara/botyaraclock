import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QBrush

from config import Config
from themes import get_theme


class AnalogClock(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self.setMinimumSize(200, 200)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update)
        self._timer.start(1000)

    def paintEvent(self, event):
        from datetime import datetime

        now = datetime.now()
        h = now.hour % 12
        m = now.minute
        s = now.second

        theme = get_theme(self.config.theme)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        painter.translate(self.width() / 2, self.height() / 2)
        painter.scale(side / 300.0, side / 300.0)

        # Draw clock face
        face_color = QColor(theme["clock_face"])
        border_color = QColor(theme["clock_border"])

        painter.setPen(QPen(border_color, 3))
        painter.setBrush(QBrush(face_color))
        painter.drawEllipse(QPointF(0, 0), 140, 140)

        # Draw hour marks
        mark_color = QColor(theme["clock_marks"])
        for i in range(12):
            angle = math.radians(i * 30 - 90)
            if i % 3 == 0:
                painter.setPen(QPen(QColor(theme["text_primary"]), 3))
                inner_r = 115
                outer_r = 130
            else:
                painter.setPen(QPen(mark_color, 1.5))
                inner_r = 122
                outer_r = 130

            x1 = inner_r * math.cos(angle)
            y1 = inner_r * math.sin(angle)
            x2 = outer_r * math.cos(angle)
            y2 = outer_r * math.sin(angle)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # Draw minute marks
        for i in range(60):
            if i % 5 != 0:
                angle = math.radians(i * 6 - 90)
                painter.setPen(QPen(mark_color, 0.5))
                x1 = 127 * math.cos(angle)
                y1 = 127 * math.sin(angle)
                x2 = 130 * math.cos(angle)
                y2 = 130 * math.sin(angle)
                painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # Draw numbers
        number_font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        painter.setFont(number_font)
        painter.setPen(QColor(theme["text_primary"]))

        for i in range(1, 13):
            angle = math.radians(i * 30 - 90)
            x = 100 * math.cos(angle) - 8
            y = 100 * math.sin(angle) + 6
            painter.drawText(QRectF(x - 5, y - 12, 26, 24),
                             Qt.AlignmentFlag.AlignCenter, str(i))

        # Draw hour hand
        hour_angle = (h + m / 60.0) * 30.0
        painter.save()
        painter.rotate(hour_angle)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(theme["clock_hour_hand"])))
        hour_hand = [
            QPointF(-4, 10),
            QPointF(-4, -65),
            QPointF(0, -72),
            QPointF(4, -65),
            QPointF(4, 10),
        ]
        from PyQt6.QtGui import QPolygonF
        painter.drawPolygon(QPolygonF(hour_hand))
        painter.restore()

        # Draw minute hand
        minute_angle = (m + s / 60.0) * 6.0
        painter.save()
        painter.rotate(minute_angle)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(theme["clock_minute_hand"])))
        minute_hand = [
            QPointF(-3, 10),
            QPointF(-3, -90),
            QPointF(0, -98),
            QPointF(3, -90),
            QPointF(3, 10),
        ]
        painter.drawPolygon(QPolygonF(minute_hand))
        painter.restore()

        # Draw second hand
        second_angle = s * 6.0
        painter.save()
        painter.rotate(second_angle)
        second_color = QColor(theme["clock_second_hand"])
        painter.setPen(QPen(second_color, 1.5))
        painter.drawLine(QPointF(0, 15), QPointF(0, -110))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(second_color))
        painter.drawEllipse(QPointF(0, -110), 3, 3)
        painter.restore()

        # Draw center dot
        center_color = QColor(theme["clock_center"])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(center_color))
        painter.drawEllipse(QPointF(0, 0), 6, 6)

        painter.setBrush(QBrush(QColor(theme["clock_face"])))
        painter.drawEllipse(QPointF(0, 0), 2.5, 2.5)

        painter.end()

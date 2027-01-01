import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QBrush

from config import Config
from themes import get_theme


class CircularProgress(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._value = 0.0
        self._max_value = 1.0
        self._text = "00:00:00"
        self._sub_text = ""
        self._thickness = 12
        self.setMinimumSize(220, 220)

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, val):
        self._value = max(0.0, min(val, self._max_value))
        self.update()

    @property
    def max_value(self):
        return self._max_value

    @max_value.setter
    def max_value(self, val):
        self._max_value = max(0.001, val)
        self.update()

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, val):
        self._text = val
        self.update()

    @property
    def sub_text(self):
        return self._sub_text

    @sub_text.setter
    def sub_text(self, val):
        self._sub_text = val
        self.update()

    def paintEvent(self, event):
        theme = get_theme(self.config.theme)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        margin = self._thickness / 2 + 8
        rect = QRectF(
            (self.width() - side) / 2 + margin,
            (self.height() - side) / 2 + margin,
            side - 2 * margin,
            side - 2 * margin,
        )

        # Background circle
        bg_pen = QPen(QColor(theme["progress_bg"]), self._thickness)
        bg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, 0, 360 * 16)

        # Progress arc
        if self._max_value > 0:
            progress = max(0.0, min(1.0, self._value / self._max_value))
        else:
            progress = 0.0

        if progress > 0:
            fg_pen = QPen(QColor(theme["progress_fg"]), self._thickness)
            fg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(fg_pen)

            start_angle = 90 * 16
            span_angle = int(-progress * 360 * 16)
            painter.drawArc(rect, start_angle, span_angle)

            # Draw end dot
            end_angle_rad = math.radians(90 - progress * 360)
            cx = rect.center().x()
            cy = rect.center().y()
            r = rect.width() / 2
            dot_x = cx + r * math.cos(end_angle_rad)
            dot_y = cy - r * math.sin(end_angle_rad)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(theme["progress_fg"])))
            painter.drawEllipse(QPointF(dot_x, dot_y), self._thickness / 2 + 2, self._thickness / 2 + 2)

            painter.setBrush(QBrush(QColor(theme["bg_primary"])))
            painter.drawEllipse(QPointF(dot_x, dot_y), self._thickness / 4, self._thickness / 4)

        # Draw center text
        painter.setPen(QColor(theme["text_primary"]))

        text_font = QFont("Segoe UI", int(side / 9), QFont.Weight.Bold)
        painter.setFont(text_font)
        text_rect = QRectF(rect.x(), rect.y(), rect.width(), rect.height() - 10)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self._text)

        # Sub text
        if self._sub_text:
            sub_font = QFont("Segoe UI", int(side / 18))
            painter.setFont(sub_font)
            painter.setPen(QColor(theme["text_secondary"]))
            sub_rect = QRectF(rect.x(), rect.y() + 30, rect.width(), rect.height())
            painter.drawText(sub_rect, Qt.AlignmentFlag.AlignCenter, self._sub_text)

        painter.end()

import math
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout,
    QSizePolicy, QFrame
)
from PyQt6.QtCore import QTimer, Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QFont
from datetime import datetime

from config import Config
from themes import get_theme
from i18n import tr


class BinaryDotWidget(QWidget):
    """Single dot for binary clock display."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._active = False
        self.setFixedSize(36, 36)

    @property
    def active(self):
        return self._active

    @active.setter
    def active(self, value: bool):
        self._active = value
        self.update()

    def paintEvent(self, event):
        theme = get_theme(self.config.theme)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height()) - 4
        x = (self.width() - size) / 2
        y = (self.height() - size) / 2
        rect = QRectF(x, y, size, size)

        if self._active:
            color = QColor(theme["binary_on"])
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(rect, 6, 6)
        else:
            color = QColor(theme["binary_off"])
            border_color = QColor(theme["border"])
            painter.setPen(QPen(border_color, 1))
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(rect, 6, 6)

        painter.end()


class BinaryClockPage(QWidget):
    """
    BCD (Binary-Coded Decimal) Clock.
    Each digit of HH:MM:SS is displayed in binary (4 bits).
    6 columns (H tens, H ones, M tens, M ones, S tens, S ones)
    4 rows (bit values: 8, 4, 2, 1)
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self._dots: list[list[BinaryDotWidget]] = []
        self._setup_ui()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_display)
        self._timer.start(1000)
        self._update_display()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 32, 32, 32)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setSpacing(24)

        # Title
        self.title_label = QLabel(tr("binary_clock", self.config.language))
        self.title_label.setObjectName("Title")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Digital time display
        self.time_label = QLabel()
        self.time_label.setObjectName("BigDisplay")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.time_label)

        main_layout.addSpacing(16)

        # Binary grid
        grid_container = QWidget()
        grid_container.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        grid_layout = QGridLayout(grid_container)
        grid_layout.setSpacing(6)
        grid_layout.setContentsMargins(0, 0, 0, 0)

        # Bit value labels on the left (8, 4, 2, 1)
        bit_values = [8, 4, 2, 1]
        for row, val in enumerate(bit_values):
            label = QLabel(str(val))
            label.setObjectName("CardTitle")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFixedWidth(28)
            grid_layout.addWidget(label, row, 0)

        # Column headers: H H : M M : S S
        col_headers = ["H", "H", "", "M", "M", "", "S", "S"]
        header_cols = [1, 2, 3, 4, 5, 6, 7, 8]

        for i, (header, col) in enumerate(zip(col_headers, header_cols)):
            if header == "":
                sep = QLabel(":")
                sep.setObjectName("CardTitle")
                sep.setAlignment(Qt.AlignmentFlag.AlignCenter)
                sep.setFixedWidth(16)
                grid_layout.addWidget(sep, -1, col)
                continue

        # Actually place headers above the grid, using row index trick
        # We'll shift the dots down by 1 row and place headers at row 0
        # Rebuild grid with headers

        # Clear and redo
        while grid_layout.count():
            item = grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Row 0: headers
        bit_label_header = QLabel("")
        bit_label_header.setFixedWidth(28)
        grid_layout.addWidget(bit_label_header, 0, 0)

        digit_columns = []  # (col_index, header_text)
        col_idx = 1

        group_labels = [("H", 2), ("M", 2), ("S", 2)]
        for group_text, count in group_labels:
            for i in range(count):
                header = QLabel(group_text)
                header.setObjectName("CardTitle")
                header.setAlignment(Qt.AlignmentFlag.AlignCenter)
                header.setFixedWidth(36)
                grid_layout.addWidget(header, 0, col_idx)
                digit_columns.append(col_idx)
                col_idx += 1

            if group_text != "S":
                sep = QLabel(":")
                sep.setObjectName("MediumDisplay")
                sep.setAlignment(Qt.AlignmentFlag.AlignCenter)
                sep.setFixedWidth(20)
                # Place separator spanning all 4 dot rows
                grid_layout.addWidget(sep, 2, col_idx, 2, 1)
                col_idx += 1

        # Rows 1-4: bit values (8, 4, 2, 1) + dots
        self._dots = []
        for digit_idx in range(6):
            col_dots = []
            for row, val in enumerate(bit_values):
                if digit_idx == 0 and row == 0:
                    # bit value labels
                    pass

                dot = BinaryDotWidget()
                actual_col = digit_columns[digit_idx]
                grid_layout.addWidget(dot, row + 1, actual_col)
                col_dots.append(dot)
            self._dots.append(col_dots)

        # Bit value labels on the left
        for row, val in enumerate(bit_values):
            label = QLabel(str(val))
            label.setObjectName("CardTitle")
            label.setAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            label.setFixedWidth(28)
            grid_layout.addWidget(label, row + 1, 0)

        main_layout.addWidget(
            grid_container, alignment=Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addSpacing(24)

        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        legend_layout.setSpacing(24)

        legend_on = QWidget()
        legend_on_layout = QHBoxLayout(legend_on)
        legend_on_layout.setContentsMargins(0, 0, 0, 0)
        legend_on_layout.setSpacing(8)

        on_dot = BinaryDotWidget()
        on_dot.active = True
        on_dot.setFixedSize(20, 20)
        on_label = QLabel("= 1 (ON)")
        on_label.setObjectName("CardTitle")
        legend_on_layout.addWidget(on_dot)
        legend_on_layout.addWidget(on_label)

        legend_off = QWidget()
        legend_off_layout = QHBoxLayout(legend_off)
        legend_off_layout.setContentsMargins(0, 0, 0, 0)
        legend_off_layout.setSpacing(8)

        off_dot = BinaryDotWidget()
        off_dot.active = False
        off_dot.setFixedSize(20, 20)
        off_label = QLabel("= 0 (OFF)")
        off_label.setObjectName("CardTitle")
        legend_off_layout.addWidget(off_dot)
        legend_off_layout.addWidget(off_label)

        legend_layout.addWidget(legend_on)
        legend_layout.addWidget(legend_off)
        main_layout.addLayout(legend_layout)

        main_layout.addStretch()

    def _update_display(self):
        now = datetime.now()
        fmt = self.config.time_format

        h = now.hour
        m = now.minute
        s = now.second

        if fmt == "12h":
            display_h = h % 12
            if display_h == 0:
                display_h = 12
            ampm = "AM" if h < 12 else "PM"
            self.time_label.setText(f"{display_h:d}:{m:02d}:{s:02d} {ampm}")
        else:
            self.time_label.setText(f"{h:02d}:{m:02d}:{s:02d}")

        # For BCD we always use 24h internally for the dots
        digits = [
            h // 10,  # H tens
            h % 10,   # H ones
            m // 10,  # M tens
            m % 10,   # M ones
            s // 10,  # S tens
            s % 10,   # S ones
        ]

        bit_values = [8, 4, 2, 1]

        for col, digit in enumerate(digits):
            if col < len(self._dots):
                for row, bit_val in enumerate(bit_values):
                    if row < len(self._dots[col]):
                        is_on = bool(digit & bit_val)
                        self._dots[col][row].active = is_on

    def on_theme_changed(self):
        for col_dots in self._dots:
            for dot in col_dots:
                dot.update()

    def on_language_changed(self):
        lang = self.config.language
        self.title_label.setText(str(tr("binary_clock", lang)))

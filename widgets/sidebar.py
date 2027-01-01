from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import pyqtSignal, Qt

from config import Config, PAGE_ORDER
from i18n import tr


PAGE_ICONS = {
    "clock": "\uf017",
    "binary_clock": "\uf0ae",
    "stopwatch": "\uf2f2",
    "timer": "\uf253",
    "pomodoro": "\uf2e7",
    "alarms": "\uf0f3",
    "world_clock": "\uf0ac",
    "info": "\uf05a",
    "settings": "\uf013",
}

# PAGE_ORDER is defined in config.py and re-exported here for backwards
# compatibility with ``from widgets.sidebar import PAGE_ORDER``.
__all__ = ["Sidebar", "PAGE_ORDER", "PAGE_ICONS"]


class Sidebar(QWidget):
    page_changed = pyqtSignal(str)

    def __init__(self, nerd_font_family: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.config = Config()
        self.nerd_font_family = nerd_font_family
        self._collapsed = self.config.sidebar_collapsed
        self._current_page = ""
        self._buttons: dict[str, QPushButton] = {}

        self._setup_ui()
        self.apply_collapsed_state()

    def _setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 8, 0, 0)
        self.main_layout.setSpacing(2)

        self.collapse_btn = QPushButton()
        self.collapse_btn.setObjectName("CollapseBtn")
        self.collapse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.collapse_btn.clicked.connect(self.toggle_collapsed)

        self._build_buttons()
        self.main_layout.addWidget(self.collapse_btn)

    def _build_buttons(self):
        """Create page buttons (and the spacer pinning Settings down)."""

        visible = self.config.visible_pages

        for page_key in PAGE_ORDER:
            if page_key == "settings":
                # Spacer before Settings so it (and the collapse button)
                # stay at the bottom even when the "info" page is hidden.
                self.main_layout.addItem(
                    QSpacerItem(
                        0, 0,
                        QSizePolicy.Policy.Minimum,
                        QSizePolicy.Policy.Expanding,
                    )
                )

            if page_key != "settings" and page_key not in visible:
                continue

            btn = QPushButton()
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(False)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.clicked.connect(
                lambda checked, key=page_key: self._on_button_clicked(key)
            )

            self._buttons[page_key] = btn
            self.main_layout.addWidget(btn)

    def _update_button_texts(self):
        lang = self.config.language
        for page_key, btn in self._buttons.items():
            icon_char = PAGE_ICONS.get(page_key, "")
            label_text = tr(page_key, lang)

            if self._collapsed:
                btn.setText(icon_char)
                btn.setToolTip(str(label_text))
                btn.setStyleSheet(
                    f"font-family: '{self.nerd_font_family}', 'Font Awesome 6 Free', monospace; "
                    f"font-size: 18px; text-align: center; padding: 14px 0px;"
                )
            else:
                btn.setText(f"  {icon_char}   {label_text}")
                btn.setToolTip("")
                btn.setStyleSheet(
                    f"font-family: '{self.nerd_font_family}', 'Font Awesome 6 Free', monospace; "
                    f"font-size: 13px; text-align: left; padding: 12px 16px;"
                )

        if self._collapsed:
            self.collapse_btn.setText("\uf101")
            self.collapse_btn.setToolTip(str(tr("expand", lang)))
            self.collapse_btn.setStyleSheet(
                f"font-family: '{self.nerd_font_family}', 'Font Awesome 6 Free', monospace; "
                f"font-size: 16px; text-align: center;"
            )
        else:
            self.collapse_btn.setText(f"  \uf100   {tr('collapse', lang)}")
            self.collapse_btn.setToolTip("")
            self.collapse_btn.setStyleSheet(
                f"font-family: '{self.nerd_font_family}', 'Font Awesome 6 Free', monospace; "
                f"font-size: 16px; text-align: left; padding: 8px 16px;"
            )

    def apply_collapsed_state(self):
        if self._collapsed:
            self.setFixedWidth(56)
        else:
            self.setFixedWidth(200)
        self._update_button_texts()
        self._highlight_current()

    def toggle_collapsed(self):
        self._collapsed = not self._collapsed
        self.config.sidebar_collapsed = self._collapsed
        self.config.save()
        self.apply_collapsed_state()

    def _on_button_clicked(self, page_key: str):
        self._current_page = page_key
        self._highlight_current()
        self.page_changed.emit(page_key)

    def _highlight_current(self):
        for key, btn in self._buttons.items():
            is_active = key == self._current_page
            btn.setProperty("active", is_active)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def set_current_page(self, page_key: str):
        self._current_page = page_key
        self._highlight_current()

    def rebuild(self):
        """Recreate page buttons from current config (language/visibility)."""

        while self.main_layout.count():
            item = self.main_layout.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is self.collapse_btn:
                # Keep the collapse button; it is re-added below.
                continue
            if widget is not None:
                widget.deleteLater()
            # Spacer items own no widget and are dropped with the item.

        self._buttons.clear()
        self._build_buttons()
        self.main_layout.addWidget(self.collapse_btn)
        self.apply_collapsed_state()

    @property
    def collapsed(self):
        return self._collapsed

import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from config import Config
from setup_wizard import SetupWizard
from app import BotyaraClock


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("BotyaraClock")
    app.setOrganizationName("Botyara")

    if hasattr(Qt, "AA_UseHighDpiPixmaps"):
        pass

    config = Config()

    if config.first_run:
        wizard = SetupWizard()
        result = wizard.exec()
        if result != SetupWizard.DialogCode.Accepted:
            config.first_run = False
            config.save()

    from themes import build_stylesheet
    app.setStyleSheet(build_stylesheet(config.theme))

    window = BotyaraClock()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

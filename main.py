"""
TrustWipe - Secure Bootable Data Sanitization Tool
Entry point for the application.

Run with:
    python main.py
"""

import sys
from PyQt6.QtWidgets import QApplication
from ui.interface import MainWindow


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

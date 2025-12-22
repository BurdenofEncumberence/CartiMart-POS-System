"""
Main entry point for CartiMart POS System
"""

import sys
from PyQt6.QtWidgets import QApplication
from Controller.controller import AppController


def main():
    """Application entry point"""
    app = QApplication(sys.argv)

    # Apply styles
    app.setStyleSheet(f"""
        QMessageBox {{
            background-color: white;
        }}
        QMessageBox QLabel {{
            color: #172C49;
            font-size: 14px;
        }}
        QMessageBox QPushButton {{
            color: #172C49;
            background-color: #F9DB00;
            border: 2px solid #172C49;
            padding: 8px 18px;
            border-radius: 6px;
            font-weight: bold;
        }}
        QMessageBox QPushButton:hover {{
            background-color: #4D93F4;
            color: white;
            border: 2px solid #2C38A1;
        }}
    """)

    # Start application
    controller = AppController()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
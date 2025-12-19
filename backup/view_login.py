from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit,
                             QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class LoginView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("System Login")
        self.setFixedSize(400, 500)
        self.setStyleSheet("background-color: #EFF4FF;")

        # Main Layout
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.setContentsMargins(50, 50, 50, 50)
        self.layout.setSpacing(20)
        self.setLayout(self.layout)

        # --- PART 1: LOGIN UI ELEMENTS ---

        # Title "Welcome"
        self.title_label = QLabel("Welcome")
        self.title_label.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: black; margin-bottom: 30px;")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.title_label)

        # Common Style for Inputs
        input_style = """
            QLineEdit {
                background-color: #FFF5F2; 
                border: 1px solid black;
                padding: 12px;
                font-size: 16px;
                color: black;
            }
        """

        # Username Input
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        self.user_input.setStyleSheet(input_style)
        self.layout.addWidget(self.user_input)

        # Password Input
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setStyleSheet(input_style)
        self.layout.addWidget(self.pass_input)

        # Login Button
        self.login_btn = QPushButton("Login")
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 12px;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: #2C38A1; 
                color: white;
            }
            QPushButton:pressed {
                background-color: #1a226b;
            }
        """)
        self.layout.addWidget(self.login_btn)

    # --- POPUP HELPER METHODS ---
    def show_error(self, message):
        msg = QMessageBox(self)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #EFF4FF;
            }
            QLabel {
                color: black;
                font-size: 14px;
            }
            QPushButton {
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 6px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #ffe0d6;
            }
        """)
        msg.exec()

    def show_success(self, message):
        msg = QMessageBox(self)
        msg.setWindowTitle("Success")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #EFF4FF; 
            }
            QLabel {
                color: black;
                font-size: 14px;
            }
            QPushButton {
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 6px 20px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #ffe0d6;
            }
        """)
        msg.exec()
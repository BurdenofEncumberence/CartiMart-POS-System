from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit,
                             QPushButton, QMessageBox, QHBoxLayout, QCheckBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QIcon
import os

FONT_FAMILY = "Doppio One"


class LoginView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("System Login")
        self.setFixedSize(400, 500)
        self.setStyleSheet(f"""
            background-color: #EFF4FF;
            font-family: {FONT_FAMILY};
        """)

        # Set window icon (taskbar and top-left corner)
        self.set_window_icon()

        # Main Layout
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.setContentsMargins(50, 50, 50, 50)
        self.layout.setSpacing(20)
        self.setLayout(self.layout)

        # GUI Elements - Logo only
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Get the absolute path to logoo.png in same directory as script
        current_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(current_dir, "logoo.png")

        # Load the logo
        logo_pixmap = QPixmap(logo_path)
        if not logo_pixmap.isNull():
            # Scale the logo to fit
            scaled_pixmap = logo_pixmap.scaled(150, 150,
                                               Qt.AspectRatioMode.KeepAspectRatio,
                                               Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(scaled_pixmap)
        # No else - if logo not found, label stays empty

        self.layout.addWidget(self.logo_label)

        # Input Style
        input_style = f"""
            QLineEdit {{
                background-color: #FFF5F2; 
                border: 1px solid black;
                padding: 12px;
                font-size: 16px;
                color: black;
                font-family: {FONT_FAMILY};
            }}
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

        checkbox_layout = QHBoxLayout()
        checkbox_layout.setContentsMargins(0, 0, 0, 0)

        self.show_password_checkbox = QCheckBox("Show Password")
        self.show_password_checkbox.setStyleSheet(f"""
            QCheckBox {{
                color: #172C49;
                font-size: 12px;
                font-weight: bold;
                font-family: {FONT_FAMILY};
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 13px;
                height: 13px;
                border: 2px solid #172C49;
                border-radius: 3px;
                background-color: white;
            }}
            QCheckBox::indicator:checked {{
                background-color: #172C49;
                border: 2px solid #172C49 ;
            }}
        """)
        self.show_password_checkbox.stateChanged.connect(self.toggle_password_visibility)

        checkbox_layout.addWidget(self.show_password_checkbox)
        checkbox_layout.addStretch()
        self.layout.addLayout(checkbox_layout)

        # Login Button
        self.login_btn = QPushButton("Login")
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setFixedHeight(55)
        self.login_btn.setFixedWidth(150)

        self.login_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 12px;
                font-size: 18px;
                font-family: {FONT_FAMILY};
                
            }}
            QPushButton:hover {{
                background-color: #2C38A1; 
                color: white;
            }}
            QPushButton:pressed {{
                background-color: #1a226b;
            }}
        """)
        self.layout.addWidget(self.login_btn)
        self.layout.addWidget(self.login_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def set_window_icon(self):
        """Set the window icon for taskbar and top-left corner"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "logoo.png")

        if os.path.exists(icon_path):
            try:
                # For window icon, we need to scale it differently (usually 32x32 or 64x64)
                icon_pixmap = QPixmap(icon_path)
                if not icon_pixmap.isNull():
                    # Scale to standard icon sizes
                    icon_32 = icon_pixmap.scaled(32, 32,
                                                 Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation)
                    icon_64 = icon_pixmap.scaled(64, 64,
                                                 Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation)

                    # Create QIcon with multiple sizes for different displays
                    window_icon = QIcon()
                    window_icon.addPixmap(icon_32)  # For normal displays
                    window_icon.addPixmap(icon_64)  # For high DPI displays

                    self.setWindowIcon(window_icon)
            except Exception:
                pass  # Silently fail if icon can't be loaded

    def toggle_password_visibility(self, state):
        """Toggle password visibility based on checkbox state"""
        if state == Qt.CheckState.Checked.value:
            self.pass_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)

    # GUI Helper Methods with Doppio One font
    def show_error(self, message):
        """GUI: Display error message"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: #EFF4FF;
                font-family: {FONT_FAMILY};
            }}
            QLabel {{
                color: black;
                font-size: 14px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton {{
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 6px 20px;
                border-radius: 4px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: #ffe0d6;
            }}
        """)
        msg.exec()

    def show_success(self, message):
        """GUI: Display success message"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Success")
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: #EFF4FF; 
                font-family: {FONT_FAMILY};
            }}
            QLabel {{
                color: black;
                font-size: 14px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton {{
                background-color: #FFF5F2;
                border: 1px solid black;
                color: black;
                padding: 6px 20px;
                border-radius: 4px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: #ffe0d6;
            }}
        """)
        msg.exec()
# All the UI stuff we need from PyQt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QFrame, QGridLayout, QScrollArea, QStackedWidget, QAbstractItemView,
    QDialog, QFormLayout, QDateEdit, QMessageBox, QComboBox, QSpinBox, QDoubleSpinBox,
    QProgressBar, QFileDialog, QApplication, QProgressDialog
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QDate, QRect
from PyQt6.QtGui import QFont, QPixmap, QColor, QCursor, QPainter, QPen, QBrush, QFontMetrics, QIcon
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtGui import QTextDocument, QPageSize
import base64
from datetime import datetime
import os

# ==========================================
# COLORS AND FONTS FOR THE APP
# ==========================================

# Main blue color we use everywhere
BASE_COLOR = "#4D93F4"

# Other colors we might use
COMPLEMENTARY_COLORS = {
    "primary": "#4D93F4",  # Main blue
    "secondary": "#75BCD9",  # Light blue/yellowish
    "accent1": "#3E76C3",  # Darker blue
    "accent2": "#3667AB",  # Even darker blue
    "accent3": "#2E5892",  # Darkest blue
    "success": "#3667AB",  # For success messages
    "warning": "#3E76C3",  # For warnings
    "danger": "#EF4444",  # For errors
    "light": "#F0F4FF",  # Light background
    "dark": "#000000"  # Changed to black for all text
}

# Font for the app
FONT_FAMILY = "Doppio One"


# ==========================================
# POPUP WINDOWS
# ==========================================

class ItemDetailsDialog(QDialog):
    """
    Popup window for adding or editing products
    You can set if it's perishable or not and add expiry date
    """

    def __init__(self, parent=None, item_data=None):
        """
        Make the dialog window
        item_data: If we're editing an item, this has the old data
        """
        super().__init__(parent)
        self.setWindowTitle("Item Details")
        self.setFixedSize(400, 350)  # Fixed size so it doesn't resize

        # Set background color
        self.setStyleSheet(f"""
            background-color: white; 
            color: {COMPLEMENTARY_COLORS['dark']};
            font-family: {FONT_FAMILY};
        """)

        # Main layout
        layout = QVBoxLayout()
        form_layout = QFormLayout()  # Form layout for labels and inputs

        # Make input fields
        self.inp_name = QLineEdit()  # Text box for name

        self.inp_category = QComboBox()  # Dropdown for category
        self.inp_category.addItems(["Food", "Beverages", "Essentials", "Other"])

        self.inp_price = QDoubleSpinBox()  # For price with decimal
        self.inp_price.setMaximum(100000)  # Max price is 100k
        self.inp_price.setPrefix("₱ ")  # Add peso sign

        self.inp_stock = QSpinBox()  # For stock count
        self.inp_stock.setMaximum(10000)  # Max 10k items

        self.inp_expiry = QDateEdit()  # Date picker for expiry
        self.inp_expiry.setDate(QDate.currentDate())  # Default to today
        self.inp_expiry.setCalendarPopup(True)  # Show calendar when clicked
        self.inp_expiry.setEnabled(False)  # Start disabled (for non-perishable)

        self.inp_type = QComboBox()  # Perishable or not
        self.inp_type.addItems(["Non-Perishable", "Perishable"])
        self.inp_type.currentIndexChanged.connect(self.toggle_expiry)

        # If we're editing, fill in the data
        if item_data:
            self.inp_name.setText(item_data['name'])
            self.inp_category.setCurrentText(item_data['category'])
            self.inp_price.setValue(float(item_data['price']))
            self.inp_stock.setValue(int(item_data['stock']))

            # Check if it's perishable and set the expiry date
            if item_data.get('is_perishable', False):
                self.inp_type.setCurrentText("Perishable")
                self.inp_expiry.setEnabled(True)
                if item_data.get('expiry'):
                    self.inp_expiry.setDate(QDate.fromString(item_data['expiry'], "yyyy-MM-dd"))
            else:
                self.inp_type.setCurrentText("Non-Perishable")

        # Add all the fields to the form
        form_layout.addRow("Item Name:", self.inp_name)
        form_layout.addRow("Category:", self.inp_category)
        form_layout.addRow("Price:", self.inp_price)
        form_layout.addRow("Stock Qty:", self.inp_stock)
        form_layout.addRow("Type:", self.inp_type)
        form_layout.addRow("Expiry Date:", self.inp_expiry)
        layout.addLayout(form_layout)

        # Make save and cancel buttons
        btn_box = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_cancel = QPushButton("Cancel")
        self.btn_save.clicked.connect(self.accept)  # Accept = save
        self.btn_cancel.clicked.connect(self.reject)  # Reject = cancel

        # Style the buttons
        for btn in [self.btn_save, self.btn_cancel]:
            btn.setFixedHeight(35)

        self.btn_save.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['primary']}; 
            color: white; 
            font-weight: bold; 
            border-radius: 5px;
            font-family: {FONT_FAMILY};
        """)
        self.btn_cancel.setStyleSheet(f"""
            background-color: #7F8C8D; 
            color: white; 
            font-weight: bold; 
            border-radius: 5px;
            font-family: {FONT_FAMILY};
        """)

        btn_box.addWidget(self.btn_cancel)
        btn_box.addWidget(self.btn_save)
        layout.addLayout(btn_box)
        self.setLayout(layout)

    def toggle_expiry(self):
        """If product is perishable, show expiry date field"""
        is_perishable = self.inp_type.currentText() == "Perishable"
        self.inp_expiry.setEnabled(is_perishable)

    def get_data(self):
        """Get all the data from the form fields"""
        return {
            "name": self.inp_name.text(),
            "category": self.inp_category.currentText(),
            "price": self.inp_price.value(),
            "stock": self.inp_stock.value(),
            "is_perishable": self.inp_type.currentText() == "Perishable",
            "expiry": self.inp_expiry.date().toString(
                "yyyy-MM-dd") if self.inp_type.currentText() == "Perishable" else None
        }


class ExportReportDialog(QDialog):
    """
    Dialog for choosing what kind of report to make
    You can pick daily, monthly, or yearly reports
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Generate Report")
        self.setFixedSize(500, 640)  # Big enough for all options
        self.setStyleSheet(f"""
            QDialog {{
                background-color: #FFFFFF;
                font-family: {FONT_FAMILY};
            }}
            QLabel {{
                color: {COMPLEMENTARY_COLORS['dark']};
                font-family: {FONT_FAMILY};
                background: transparent;
                font-size: 13px;
            }}
            QComboBox {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: #FFFFFF;
                border: 2px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-family: {FONT_FAMILY};
                font-size: 14px;
                min-height: 30px;
            }}
            QComboBox:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {COMPLEMENTARY_COLORS['dark']};
                width: 0;
                height: 0;
            }}
            QComboBox QAbstractItemView {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: #FFFFFF;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: #FFFFFF;
                border: 2px solid #D1D5DB;
                padding: 5px;
            }}
            QSpinBox {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: #FFFFFF;
                border: 2px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-family: {FONT_FAMILY};
                font-size: 14px;
                min-height: 30px;
            }}
            QSpinBox:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }}
            QDateEdit {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: #FFFFFF;
                border: 2px solid #D1D5DB;
                border-radius: 6px;
                padding: 10px;
                font-family: {FONT_FAMILY};
                font-size: 14px;
                min-height: 30px;
            }}
            QDateEdit:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }}
            QDateEdit::drop-down {{
                border: none;
                width: 30px;
            }}
            QDateEdit::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {COMPLEMENTARY_COLORS['dark']};
                width: 0;
                height: 0;
            }}
            QCalendarWidget {{
                background-color: white;
            }}
            QCalendarWidget QToolButton {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: white;
                font-size: 12px;
                font-weight: bold;
            }}
            QCalendarWidget QMenu {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: white;
            }}
            QCalendarWidget QSpinBox {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: white;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: white;
            }}
            QCalendarWidget QAbstractItemView {{
                color: {COMPLEMENTARY_COLORS['dark']};
                background-color: white;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: white;
            }}
            QPushButton {{
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-family: {FONT_FAMILY};
                font-size: 14px;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        # Title at the top
        title = QLabel("📊 Generate PDF Report")
        title.setFont(QFont(FONT_FAMILY, 19, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; padding-bottom: 10px; font-size: 19px;")
        layout.addWidget(title)

        # Line separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #E5E7EB; max-height: 2px;")
        layout.addWidget(line)
        layout.addSpacing(10)

        # Report type dropdown
        type_label = QLabel("Report Type:")
        type_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        layout.addWidget(type_label)

        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems(["Daily Report", "Monthly Report", "Yearly Report"])
        self.report_type_combo.currentTextChanged.connect(self.update_ui)
        layout.addWidget(self.report_type_combo)
        layout.addSpacing(15)

        # ==========================================
        # DAILY REPORT OPTIONS
        # ==========================================
        self.date_frame = QFrame()
        date_frame_layout = QVBoxLayout(self.date_frame)
        date_frame_layout.setContentsMargins(0, 0, 0, 0)
        date_frame_layout.setSpacing(10)

        date_label = QLabel("Select Date:")
        date_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        date_frame_layout.addWidget(date_label)

        self.date_selector = QDateEdit()
        self.date_selector.setDate(QDate.currentDate())
        self.date_selector.setCalendarPopup(True)
        self.date_selector.setDisplayFormat("MMMM dd, yyyy")
        date_frame_layout.addWidget(self.date_selector)
        layout.addWidget(self.date_frame)

        # ==========================================
        # MONTHLY REPORT OPTIONS
        # ==========================================
        self.month_frame = QFrame()
        self.month_frame.setVisible(False)  # Hidden by default
        month_frame_layout = QVBoxLayout(self.month_frame)
        month_frame_layout.setContentsMargins(0, 0, 0, 0)
        month_frame_layout.setSpacing(10)

        month_label = QLabel("Select Month:")
        month_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        month_frame_layout.addWidget(month_label)

        self.month_combo = QComboBox()
        self.month_combo.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.month_combo.setCurrentIndex(QDate.currentDate().month() - 1)
        month_frame_layout.addWidget(self.month_combo)

        month_frame_layout.addSpacing(10)

        month_year_label = QLabel("Year:")
        month_year_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        month_frame_layout.addWidget(month_year_label)

        self.month_year_spin = QSpinBox()
        self.month_year_spin.setRange(2020, QDate.currentDate().year())
        self.month_year_spin.setValue(QDate.currentDate().year())
        month_frame_layout.addWidget(self.month_year_spin)

        layout.addWidget(self.month_frame)

        # ==========================================
        # YEARLY REPORT OPTIONS
        # ==========================================
        self.year_frame = QFrame()
        self.year_frame.setVisible(False)  # Hidden by default
        year_frame_layout = QVBoxLayout(self.year_frame)
        year_frame_layout.setContentsMargins(0, 0, 0, 0)
        year_frame_layout.setSpacing(10)

        # Year selection
        year_label = QLabel("Select Year:")
        year_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        year_frame_layout.addWidget(year_label)

        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, QDate.currentDate().year())
        self.year_spin.setValue(QDate.currentDate().year())
        year_frame_layout.addWidget(self.year_spin)

        year_frame_layout.addSpacing(12)

        # Date range section (optional)
        range_label = QLabel("📅 Date Range (Optional):")
        range_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-weight: bold; font-size: 14px;")
        year_frame_layout.addWidget(range_label)

        # Start month
        start_label = QLabel("From Month:")
        start_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 12px;")
        year_frame_layout.addWidget(start_label)

        self.start_month_combo = QComboBox()
        self.start_month_combo.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.start_month_combo.setCurrentIndex(0)
        year_frame_layout.addWidget(self.start_month_combo)

        year_frame_layout.addSpacing(8)

        # End month
        end_label = QLabel("To Month:")
        end_label.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 12px;")
        year_frame_layout.addWidget(end_label)

        self.end_month_combo = QComboBox()
        self.end_month_combo.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.end_month_combo.setCurrentIndex(11)
        year_frame_layout.addWidget(self.end_month_combo)

        layout.addWidget(self.year_frame)

        # Info label at bottom
        self.info_label = QLabel("📅 Select a date for the daily report")
        self.info_label.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            font-style: italic;
            padding: 14px;
            background-color: #F9FAFB;
            border-radius: 6px;
            border: 1px solid #E5E7EB;
        """)
        layout.addWidget(self.info_label)

        layout.addStretch()

        # Cancel and Generate buttons at bottom
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setFixedHeight(45)
        self.btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: #6B7280;
                color: white;
            }}
            QPushButton:hover {{
                background-color: #4B5563;
            }}
        """)
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)

        self.btn_generate = QPushButton("📄 Generate PDF")
        self.btn_generate.setFixedHeight(45)
        self.btn_generate.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['primary']};
                color: white;
            }}
            QPushButton:hover {{
                background-color: {COMPLEMENTARY_COLORS['accent1']};
            }}
        """)
        self.btn_generate.clicked.connect(self.accept)
        button_layout.addWidget(self.btn_generate)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def update_ui(self, report_type):
        """Show/hide the right options based on report type"""
        self.date_frame.setVisible(False)
        self.month_frame.setVisible(False)
        self.year_frame.setVisible(False)

        if report_type == "Daily Report":
            self.date_frame.setVisible(True)
            self.info_label.setText("📅 Select a specific date for the daily report")
        elif report_type == "Monthly Report":
            self.month_frame.setVisible(True)
            self.info_label.setText("📊 Select month and year for the monthly report")
        elif report_type == "Yearly Report":
            self.year_frame.setVisible(True)
            self.info_label.setText("📈 Select year and date range (e.g., Jan-Dec or Aug-Nov)")

    def get_report_type(self):
        return self.report_type_combo.currentText()

    def get_date(self):
        return self.date_selector.date().toPyDate()

    def get_month(self):
        return self.month_combo.currentIndex() + 1

    def get_year(self):
        return self.year_spin.value()

    def get_start_month(self):
        return self.start_month_combo.currentIndex() + 1

    def get_end_month(self):
        return self.end_month_combo.currentIndex() + 1


# ==========================================
# CUSTOM UI WIDGETS
# ==========================================

class DashboardCard(QFrame):
    """
    A card for the dashboard that shows a number and can be clicked
    Like a box that shows "Total Sales: ₱1000" and you can click it
    """

    clicked = pyqtSignal()  # Signal emitted when card is clicked

    def __init__(self, title, value, color, subtitle="", subtitle_color="gray"):
        """
        Make a dashboard card
        title: What the card is about (like "Total Sales")
        value: The main number to show (like "₱ 1000")
        color: Background color
        subtitle: Smaller text below the value
        subtitle_color: Color of the subtitle
        """
        super().__init__()
        self.setStyleSheet(f"""
            DashboardCard {{
                background-color: {color}; 
                border-radius: 15px;
                font-family: {FONT_FAMILY};
                border: 2px solid transparent;
            }}
            DashboardCard:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }}
        """)
        self.setFixedSize(180, 180)  # Fixed size card
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))  # Show hand cursor

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 20, 15, 20)
        self.setLayout(layout)

        # Title label at top
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            font-weight: bold; 
            background-color: transparent;
            font-family: {FONT_FAMILY};
        """)
        lbl_title.setWordWrap(True)  # Wrap long text
        lbl_title.setMaximumWidth(150)
        layout.addWidget(lbl_title)
        layout.addStretch()

        # Main value in the middle (big number)
        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 24px; 
            font-weight: bold; 
            background-color: transparent;
            font-family: {FONT_FAMILY};
        """)
        self.lbl_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_value.setWordWrap(True)
        layout.addWidget(self.lbl_value)

        # Subtitle at bottom
        self.lbl_sub = QLabel(subtitle)
        self.lbl_sub.setStyleSheet(f"""
            color: {subtitle_color}; 
            font-size: 10px; 
            font-weight: bold; 
            background-color: transparent; 
            margin-top: 5px;
            font-family: {FONT_FAMILY};
        """)
        self.lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_sub.setWordWrap(True)
        self.lbl_sub.setMaximumWidth(150)
        layout.addWidget(self.lbl_sub)
        layout.addStretch()

    def mousePressEvent(self, event):
        """When someone clicks the card, emit the clicked signal"""
        self.clicked.emit()

    def update_data(self, value, subtitle, color=None):
        """
        Update the card with new data
        value: New main value
        subtitle: New subtitle text
        color: New subtitle color (optional)
        """
        # Update the big number
        if self.lbl_value:
            self.lbl_value.setText(value)

        # Update the subtitle
        if self.lbl_sub:
            self.lbl_sub.setText(subtitle)

            # Change subtitle color if we got a new one
            if color:
                self.lbl_sub.setStyleSheet(f"""
                    color: {color}; 
                    font-size: 10px; 
                    font-weight: bold; 
                    background-color: transparent; 
                    margin-top: 5px;
                    font-family: {FONT_FAMILY};
                """)

        # Make sure the UI updates
        self.update()
        self.repaint()


class ProductCard(QFrame):
    """
    A card that shows a product in the POS screen
    Shows product name, price, stock, and picture
    """

    clicked = pyqtSignal()  # Signal when clicked (to add to cart)

    def __init__(self, name, price, stock, icon_pixmap=None):
        """
        Make a product card
        name: Product name
        price: Product price
        stock: How many in stock
        icon_pixmap: Product picture (optional)
        """
        super().__init__()
        self.setFixedSize(185, 200)  # Fixed size for all product cards
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))  # Hand cursor

        # Choose background color based on stock
        border_color = "#e0e0e0"
        bg_color = "white"
        if stock <= 0:
            bg_color = "#f2f2f2"  # Gray out if out of stock

        self.setStyleSheet(f"""
            ProductCard {{
                background-color: {bg_color};
                border-radius: 15px;
                border: 1px solid {border_color};
                font-family: {FONT_FAMILY};
            }}
            ProductCard:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)
        self.setLayout(layout)

        # Product image at top
        img_label = QLabel()
        img_label.setFixedSize(70, 70)  # Fixed image size
        img_label.setStyleSheet("background-color: transparent; border: none;")

        if icon_pixmap:
            # Resize the image to fit
            scaled_pixmap = icon_pixmap.scaled(
                QSize(65, 65),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            img_label.setPixmap(scaled_pixmap)
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Center the image
        h_center = QHBoxLayout()
        h_center.addStretch()
        h_center.addWidget(img_label)
        h_center.addStretch()
        layout.addLayout(h_center)
        layout.addSpacing(10)

        # Product name
        lbl_name = QLabel(name)
        lbl_name.setStyleSheet(f"""
            font-weight: bold; 
            font-size: 13px; 
            color: {COMPLEMENTARY_COLORS['dark']}; 
            background-color: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # If name is too long, cut it off with "..."
        font_metrics = lbl_name.fontMetrics()
        elided_text = font_metrics.elidedText(name, Qt.TextElideMode.ElideRight, 150)
        lbl_name.setText(elided_text)
        layout.addWidget(lbl_name)

        # Product price
        lbl_price = QLabel(f"₱ {price:.2f}")
        lbl_price.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 15px; 
            font-weight: bold; 
            background-color: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        lbl_price.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(lbl_price)

        # Stock information
        stock_text = f"Stock: {stock}" if stock > 0 else "OUT OF STOCK"
        stock_color = "gray" if stock > 10 else "#D32F2F"  # Red if low stock
        lbl_stock = QLabel(stock_text)
        lbl_stock.setStyleSheet(f"""
            color: {stock_color}; 
            font-size: 12px; 
            background-color: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        lbl_stock.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(lbl_stock)
        layout.addStretch()

    def mousePressEvent(self, event):
        """When clicked, emit the clicked signal"""
        self.clicked.emit()


class GradientProgressBar(QProgressBar):
    """
    A progress bar with colors that change based on percentage
    Used in reports to show goal progress
    """

    def __init__(self):
        """Make a gradient progress bar"""
        super().__init__()
        self.setTextVisible(True)  # Show percentage text
        self.setMaximumHeight(25)  # Not too tall
        self.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COMPLEMENTARY_COLORS['dark']};
                border-radius: 10px;
                text-align: center;
                color: {COMPLEMENTARY_COLORS['dark']};
                font-weight: bold;
                background-color: {COMPLEMENTARY_COLORS['light']};
                font-family: {FONT_FAMILY};
            }}
            QProgressBar::chunk {{
                border-radius: 8px;
            }}
        """)

    def set_progress_color(self, percentage):
        """
        Choose color based on how full the bar is
        percentage: How full (0-100)
        """
        if percentage >= 75:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent1']}, stop:1 #2E5892)"
        elif percentage >= 50:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent2']}, stop:1 #3667AB)"
        else:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['primary']}, stop:1 #4584DC)"


class SimpleBarChart(QWidget):
    """
    A simple bar chart widget for showing top products
    Draws bars based on data
    """

    def __init__(self):
        """Make a bar chart"""
        super().__init__()
        self.data = []  # Will hold (name, value) pairs
        self.setMinimumHeight(200)  # Minimum size
        self.setMinimumWidth(300)
        self.setMouseTracking(True)  # For hover effects if needed

    def set_data(self, data):
        """
        Set the data to show in the chart
        data: List of (name, value) tuples
        """
        self.data = data
        self.update()  # Redraw the chart

    def paintEvent(self, event):
        """Draw the bar chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)  # Smooth lines

        w = self.width()
        h = self.height()
        margin_left = 40  # Space for y-axis labels
        margin_bottom = 40  # Space for x-axis labels
        margin_top = 30  # Space at top
        margin_right = 20  # Space at right
        graph_w = w - margin_left - margin_right  # Width for bars
        graph_h = h - margin_bottom - margin_top  # Height for bars

        # If no data, show message
        if not self.data:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No Data Available")
            return

        # Find maximum value to scale the bars
        max_val = max(d[1] for d in self.data) if self.data else 10
        max_val = int(max_val * 1.1)  # Add 10% padding

        # Setup pens for drawing
        pen_grid = QPen(QColor("#E5E7EB"), 1, Qt.PenStyle.DashLine)  # Grid lines
        pen_text = QPen(QColor(COMPLEMENTARY_COLORS['dark']))  # Text color
        painter.setFont(QFont(FONT_FAMILY))

        # Draw grid lines and y-axis labels
        steps = 4  # Number of grid lines
        for i in range(steps + 1):
            y_ratio = i / steps
            y_pos = margin_top + graph_h - (graph_h * y_ratio)  # Calculate y position
            value = int(max_val * y_ratio)  # Value at this line
            painter.setPen(pen_text)
            painter.drawText(0, int(y_pos) - 5, margin_left - 5, 20,
                             Qt.AlignmentFlag.AlignRight, str(value))
            painter.setPen(pen_grid)
            painter.drawLine(margin_left, int(y_pos), w - margin_right, int(y_pos))

        num_bars = len(self.data)
        if num_bars == 0:
            return

        # Calculate bar positions
        total_slots = num_bars
        slot_width = graph_w / total_slots  # Space for each bar
        bar_width = slot_width * 0.6  # Bar takes 60% of slot
        gap = slot_width * 0.2  # 20% gap on each side

        bar_color = QColor(COMPLEMENTARY_COLORS['primary'])

        # Draw each bar
        for i, (name, val) in enumerate(self.data):
            x_start = margin_left + (i * slot_width) + gap
            bar_height = (val / max_val) * graph_h  # Height based on value
            y_start = margin_top + graph_h - bar_height  # Bottom to top

            rect = QRect(int(x_start), int(y_start), int(bar_width), int(bar_height))
            painter.setBrush(QBrush(bar_color))  # Fill color
            painter.setPen(Qt.PenStyle.NoPen)  # No border
            painter.drawRoundedRect(rect, 4, 4)  # Rounded corners

            # Draw value above bar
            painter.setPen(QColor(COMPLEMENTARY_COLORS['dark']))
            painter.drawText(int(x_start - 5), int(y_start - 20), int(bar_width + 10), 20,
                             Qt.AlignmentFlag.AlignCenter, str(val))

            # Draw product name below bar
            painter.setPen(QColor("#4B5563"))
            fm = QFontMetrics(QFont(FONT_FAMILY))
            elided_name = fm.elidedText(name, Qt.TextElideMode.ElideRight, int(bar_width + 20))
            painter.drawText(int(x_start - 10), h - margin_bottom + 5, int(bar_width + 20), 20,
                             Qt.AlignmentFlag.AlignCenter, elided_name)

    def mouseMoveEvent(self, event):
        """Handle mouse movement (could add tooltips later)"""
        pass


class ReceiptPrinter:
    """Prints receipts to A4 paper with proper formatting"""

    # --------------------------------------------------
    # LOAD LOGO FROM FILE
    # --------------------------------------------------
    @staticmethod
    def load_logo_base64(path):
        """Load logo image and convert to base64 for HTML"""
        try:
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            return None

    # --------------------------------------------------
    # CREATE HTML FOR RECEIPT
    # --------------------------------------------------
    @staticmethod
    def generate_receipt_html(
            transactions,
            total_amount,
            cashier_name="Cashier",
            logo_path="cartimart_logo.png"
    ):
        """Make HTML that looks like a receipt"""
        now = datetime.now()
        date_now = now.strftime("%B %d, %Y")
        time_now = now.strftime("%I:%M %p")

        # Try to load logo
        logo_b64 = ReceiptPrinter.load_logo_base64(logo_path)
        logo_html = (
            f'<img class="logo" src="data:image/png;base64,{logo_b64}">'
            if logo_b64 else ""
        )

        # Build HTML string
        html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
@page {{
    size: A4;
    margin: 18mm;
}}

* {{
    box-sizing: border-box;
}}

body {{
    font-family: Arial, sans-serif;
    color: #000;
}}

.page {{
    min-height: 100%;
    display: flex;
    flex-direction: column;
}}

.header {{
    text-align: center;
    border-bottom: 4pt solid #000;
    padding-bottom: 22pt;
    margin-bottom: 28pt;
}}

.logo {{
    max-width: 220pt;
    margin-bottom: 18pt;
}}

.header h1 {{
    font-size: 42pt;
    margin-bottom: 8pt;
}}

.header p {{
    font-size: 18pt;
    line-height: 1.6;
}}

.info {{
    border-bottom: 2pt solid #333;
    padding-bottom: 22pt;
    margin-bottom: 32pt;
}}

.info-row {{
    display: flex;
    justify-content: space-between;
    font-size: 17pt;
    margin: 14pt 0;
}}

.transaction {{
    border: 3pt solid #000;
    margin-bottom: 36pt;
    page-break-inside: avoid;
}}

.transaction-header {{
    background: #000;
    color: white;
    padding: 18pt;
    font-size: 19pt;
}}

.transaction-time {{
    display: block;
    font-size: 14pt;
    margin-top: 8pt;
}}

.items-table {{
    width: 100%;
    border-collapse: collapse;
}}

.items-table th {{
    background: #eaeaea;
    padding: 14pt;
    font-size: 17pt;
    border-bottom: 3pt solid #000;
}}

.items-table td {{
    padding: 18pt 14pt;
    font-size: 16pt;
    border-bottom: 1.5pt solid #ccc;
    line-height: 1.8;
}}

.items-table tbody tr:nth-child(even) {{
    background: #f9f9f9;
}}

.qty {{
    text-align: center;
    font-weight: bold;
    font-size: 16pt;
}}

.price {{
    text-align: right;
    font-weight: bold;
    font-size: 16pt;
}}

.transaction-total {{
    display: flex;
    justify-content: space-between;
    padding: 18pt;
    font-size: 18pt;
    font-weight: bold;
    background: #f2f2f2;
    border-top: 3pt solid #000;
}}

.grand-total {{
    border-top: 4pt double #000;
    padding-top: 30pt;
    margin-top: 40pt;
}}

.total-row {{
    display: flex;
    justify-content: space-between;
    font-size: 28pt;
    font-weight: bold;
}}

.footer {{
    margin-top: auto;
    padding-top: 30pt;
    border-top: 3pt solid #000;
    text-align: center;
}}

.footer strong {{
    display: block;
    font-size: 22pt;
    margin-bottom: 22pt;
}}

.footer p {{
    font-size: 15pt;
    margin: 14pt 0;
    line-height: 1.9;
}}
</style>
</head>

<body>
<div class="page">

<div class="header">
    {logo_html}
    <h1>CARTIMART</h1>
    <p>Point of Sale System</p>
    <p>Transaction Receipt</p>
</div>

<div class="info">
    <div class="info-row"><strong>Date:</strong><span>{date_now}</span></div>
    <div class="info-row"><strong>Time:</strong><span>{time_now}</span></div>
    <div class="info-row"><strong>Cashier:</strong><span>{cashier_name}</span></div>
    <div class="info-row"><strong>Total Transactions:</strong><span>{len(transactions)}</span></div>
</div>
"""

        # Add each transaction to HTML
        for i, txn in enumerate(transactions, 1):
            html += f"""
<div class="transaction">
    <div class="transaction-header">
        Transaction #{i} — {txn['transaction_id']}
        <span class="transaction-time">{txn['time']}</span>
    </div>

    <table class="items-table">
        <thead>
            <tr>
                <th style="width:55%;">Item</th>
                <th style="width:15%;" class="qty">Qty</th>
                <th style="width:30%;" class="price">Amount</th>
            </tr>
        </thead>
        <tbody>
"""

            # Parse items if they exist
            if txn["items"] and txn["items"] != "No items":
                for raw in txn["items"].split(", "):
                    if " (x" in raw:
                        name, qty = raw.rsplit(" (x", 1)
                        qty = qty.rstrip(")")
                    else:
                        name, qty = raw, "1"

                    html += f"""
            <tr>
                <td>{name}</td>
                <td class="qty">{qty}</td>
                <td class="price">{txn['amount']}</td>
            </tr>
"""
            else:
                html += """
            <tr>
                <td colspan="3" style="text-align:center;color:#777;">
                    No item details available
                </td>
            </tr>
"""

            html += """
        </tbody>
    </table>

    <div class="transaction-total">
        <span>Transaction Subtotal</span>
        <span>{amount}</span>
    </div>
</div>
""".replace("{amount}", txn["amount"])

        # Add footer with total
        html += f"""
<div class="grand-total">
    <div class="total-row">
        <span>TOTAL SALES</span>
        <span>₱ {total_amount:,.2f}</span>
    </div>
</div>

<div class="footer">
    <strong>Thank you for using CartiMart!</strong>
    <p>This is an electronically generated receipt.</p>
    <p>Generated: {now.strftime("%Y-%m-%d %H:%M:%S")}</p>
    <p>For inquiries, contact your store manager.</p>
</div>

</div>
</body>
</html>
"""
        return html

    # --------------------------------------------------
    # PRINT TO PRINTER
    # --------------------------------------------------
    @staticmethod
    def print_receipt(html, parent=None):
        """Send the HTML to printer"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            dialog = QPrintDialog(printer, parent)

            if dialog.exec() == QPrintDialog.DialogCode.Accepted:
                doc = QTextDocument()
                doc.setHtml(html)
                doc.print(printer)
                return True
            return False
        except Exception as e:
            QMessageBox.warning(parent, "Print Error", str(e))
            return False

    # --------------------------------------------------
    # SAVE AS PDF
    # --------------------------------------------------
    @staticmethod
    def save_receipt_pdf(html, filename, parent=None):
        """Save receipt as PDF file"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))

            doc = QTextDocument()
            doc.setHtml(html)
            doc.print(printer)
            return True
        except Exception as e:
            QMessageBox.warning(parent, "Save Error", str(e))
            return False


class TransactionHistoryDialog(QDialog):
    """Popup that shows today's transactions"""

    def __init__(self, parent=None):
        """Make transaction history dialog"""
        super().__init__(parent)
        self.setWindowTitle("Today's Transaction History")
        self.setFixedSize(650, 550)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
        """)

        # Store data for printing later
        self.transactions_data = []
        self.total_sales = 0.0
        self.cashier_name = "Cashier"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Title
        title = QLabel(f"Today's Transaction History")
        title.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; padding: 5px; border-bottom: 2px solid #E2E8F0;")
        layout.addWidget(title)

        # Date label
        self.lbl_date = QLabel("")
        self.lbl_date.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 12px; margin-top: 10px;")
        layout.addWidget(self.lbl_date)

        # Summary label
        self.lbl_summary = QLabel("")
        self.lbl_summary.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 12px; margin-bottom: 10px;")
        layout.addWidget(self.lbl_summary)

        # Scroll area for table
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
                font-family: {FONT_FAMILY};
            }}
            QScrollBar:vertical {{
                border: none;
                background: #f0f0f0;
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background: {COMPLEMENTARY_COLORS['primary']};
                min-height: 30px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

        # Table for transactions
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Time", "Transaction ID", "Items", "Amount"])
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                color: {COMPLEMENTARY_COLORS['dark']};
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
                outline: 0;
            }}
            QHeaderView::section {{
                background-color: {COMPLEMENTARY_COLORS['light']};
                color: {COMPLEMENTARY_COLORS['dark']};  
                font-weight: bold;
                padding: 12px; 
                border: none;
                border-bottom: 2px solid #e5e7eb;
            }}
            QTableWidget::item {{
                padding-left: 10px;
                padding-right: 10px;
                border-bottom: 1px solid #f3f4f6;
            }}
            QTableWidget::item:selected {{
                background-color: {COMPLEMENTARY_COLORS['primary']};
                color: {COMPLEMENTARY_COLORS['dark']};
            }}
        """)

        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        scroll_area.setWidget(self.table)
        layout.addWidget(scroll_area)

        # Total sales summary at bottom
        summary_frame = QFrame()
        summary_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COMPLEMENTARY_COLORS['light']};
                border-radius: 8px;
                padding: 10px;
                border: 1px solid #E2E8F0;
            }}
        """)

        summary_layout = QHBoxLayout(summary_frame)
        self.lbl_total = QLabel("")
        self.lbl_total.setFont(QFont(FONT_FAMILY, 14, QFont.Weight.Bold))
        self.lbl_total.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']};")
        summary_layout.addWidget(self.lbl_total)
        summary_layout.addStretch()
        layout.addWidget(summary_frame)

        # Buttons at bottom
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # Print button
        btn_print = QPushButton("🖨️  Print Receipt")
        btn_print.setFixedHeight(40)
        btn_print.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['primary']};
                color: white;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: {COMPLEMENTARY_COLORS['accent1']};
            }}
        """)
        btn_print.clicked.connect(self.print_receipt)
        button_layout.addWidget(btn_print)

        # Export PDF button
        btn_export = QPushButton("📄 Export PDF")
        btn_export.setFixedHeight(40)
        btn_export.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['accent2']};
                color: white;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: {COMPLEMENTARY_COLORS['accent3']};
            }}
        """)
        btn_export.clicked.connect(self.export_pdf)
        button_layout.addWidget(btn_export)

        # Close button
        btn_close = QPushButton("Close")
        btn_close.setFixedHeight(40)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background-color: #6B7280;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: #4B5563;
            }}
        """)
        btn_close.clicked.connect(self.accept)
        button_layout.addWidget(btn_close)

        layout.addLayout(button_layout)

    def update_data(self, transactions, total_amount, cashier_name="Cashier"):
        """
        Fill the dialog with transaction data
        transactions: List of transaction info
        total_amount: Total money today
        cashier_name: Who's logged in
        """
        from datetime import datetime

        # Save data for printing
        self.transactions_data = transactions
        self.total_sales = total_amount
        self.cashier_name = cashier_name

        # Update date
        self.lbl_date.setText(f"Date: {datetime.now().strftime('%B %d, %Y')}")

        # Update summary
        self.lbl_summary.setText(f"Total Transactions: {len(transactions)} | Cashier: {cashier_name}")

        # Update total
        self.lbl_total.setText(f"Total Sales Today: ₱ {total_amount:,.2f}")

        # Fill the table
        self.table.setRowCount(len(transactions))
        for i, transaction in enumerate(transactions):
            self.table.setItem(i, 0, QTableWidgetItem(transaction['time']))
            self.table.setItem(i, 1, QTableWidgetItem(transaction['transaction_id']))
            self.table.setItem(i, 2, QTableWidgetItem(transaction['items']))
            self.table.setItem(i, 3, QTableWidgetItem(transaction['amount']))

    def print_receipt(self):
        """Print the receipt"""
        if not self.transactions_data:
            QMessageBox.warning(self, "No Data", "No transactions to print.")
            return

        # Make HTML for receipt
        html = ReceiptPrinter.generate_receipt_html(
            self.transactions_data,
            self.total_sales,
            self.cashier_name
        )

        # Print it
        if ReceiptPrinter.print_receipt(html, self):
            QMessageBox.information(
                self,
                "✅ Print Sent",
                "Receipt has been sent to the printer."
            )

    def export_pdf(self):
        """Save receipt as PDF file"""
        if not self.transactions_data:
            QMessageBox.warning(self, "No Data", "No transactions to export.")
            return

        # Ask where to save
        from datetime import datetime
        default_filename = f"CartiMart_Receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Receipt",
            default_filename,
            "PDF Files (*.pdf)"
        )

        if filename:
            if not filename.lower().endswith('.pdf'):
                filename += '.pdf'

            # Make HTML
            html = ReceiptPrinter.generate_receipt_html(
                self.transactions_data,
                self.total_sales,
                self.cashier_name
            )

            # Save PDF
            if ReceiptPrinter.save_receipt_pdf(html, filename, self):
                QMessageBox.information(
                    self,
                    "✅ Export Success",
                    f"Receipt saved successfully!\n\nFile: {os.path.basename(filename)}"
                )


# ==========================================
# MAIN PAGES OF THE APP
# ==========================================

class DashboardPage(QWidget):
    """
    First page you see after login (for owners)
    Shows sales numbers, stock alerts, and recent transactions
    """

    # Signals that get sent when cards are clicked
    sales_card_clicked = pyqtSignal()
    stock_card_clicked = pyqtSignal()
    inventory_card_clicked = pyqtSignal()

    def __init__(self):
        """Make dashboard page"""
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        # Page title
        title = QLabel("Dashboard Overview")
        title.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background-color: transparent;")
        layout.addWidget(title)

        subtitle = QLabel("System Status")
        subtitle.setFont(QFont(FONT_FAMILY, 12))
        subtitle.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; margin-bottom: 10px; background-color: transparent;")
        layout.addWidget(subtitle)
        layout.addSpacing(30)

        # Three cards at the top
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(40)
        cards_layout.addSpacing(30)

        # Sales card
        self.card_sales = DashboardCard("Total Sales", "₱ 0.00", COMPLEMENTARY_COLORS['primary'], "Today's Sales",
                                        "#E0F2FE")
        self.card_sales.clicked.connect(self.sales_card_clicked)
        cards_layout.addWidget(self.card_sales)

        # Stock alerts card
        self.card_stock = DashboardCard("Low Stock", "0", COMPLEMENTARY_COLORS['accent1'], "Items Need Restocking",
                                        "#FFB6C1")
        self.card_stock.clicked.connect(self.stock_card_clicked)
        cards_layout.addWidget(self.card_stock)

        # Inventory value card
        self.card_inventory_value = DashboardCard("Inventory Value", "₱ 0.00", COMPLEMENTARY_COLORS['accent2'],
                                                  "Total Stock Value", "#E0F2FE")
        self.card_inventory_value.clicked.connect(self.inventory_card_clicked)
        cards_layout.addWidget(self.card_inventory_value)

        cards_layout.addStretch()
        layout.addLayout(cards_layout)
        layout.addSpacing(60)

        # Recent transactions section
        lbl_activity = QLabel("Recent Transactions")
        lbl_activity.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        lbl_activity.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background-color: transparent;")
        layout.addWidget(lbl_activity)

        # Scroll area for the table
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setMinimumHeight(280)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
                font-family: {FONT_FAMILY};
            }}
            QScrollBar:vertical {{
                border: none;
                background: #f0f0f0;
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background: {COMPLEMENTARY_COLORS['primary']};
                min-height: 30px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

        # Table for transactions
        self.dash_table = QTableWidget(0, 4)
        self.dash_table.setHorizontalHeaderLabels(["Time", "Transaction ID", "Items", "Amount"])
        self.dash_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dash_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dash_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.dash_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.dash_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                color: {COMPLEMENTARY_COLORS['dark']};
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
                outline: 0;
            }}
            QHeaderView::section {{
                background-color: {COMPLEMENTARY_COLORS['light']};
                color: {COMPLEMENTARY_COLORS['dark']};  
                font-weight: bold;
                padding: 12px; 
                border: none;
                border-bottom: 2px solid #e5e7eb;
            }}
            QTableWidget::item {{
                padding-left: 10px;
                padding-right: 10px;
                border-bottom: 1px solid #f3f4f6;
            }}
            QTableWidget::item:selected {{
                background-color: {COMPLEMENTARY_COLORS['primary']};
                color: {COMPLEMENTARY_COLORS['dark']};
            }}
        """)

        self.dash_table.verticalHeader().setVisible(False)
        self.dash_table.setShowGrid(False)
        scroll_area.setWidget(self.dash_table)
        layout.addWidget(scroll_area)
        layout.addStretch()


class PosPage(QWidget):
    """
    Point of Sale page where cashiers scan items
    Has product grid on left, shopping cart on right
    """

    # Signal for when someone wants to see transaction history
    show_history_requested = pyqtSignal()

    def __init__(self):
        """Make POS page"""
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # Left side - products
        left_container = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_container.setLayout(left_layout)

        # Page title
        title_pos = QLabel("Point of Sale (POS)")
        title_pos.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
        title_pos.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background-color: transparent;")
        left_layout.addWidget(title_pos)
        left_layout.addSpacing(15)

        # Search and filter row
        search_filter_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search items...")
        self.search_input.setFixedHeight(40)
        self.search_input.setStyleSheet(f"""
            padding: 8px; 
            border-radius: 10px; 
            border: 1px solid #ccc; 
            color: {COMPLEMENTARY_COLORS['dark']}; 
            background-color: white;
            font-family: {FONT_FAMILY};
        """)
        search_filter_row.addWidget(self.search_input, 60)
        search_filter_row.addSpacing(20)

        # Category filter buttons
        self.btn_food = QPushButton("Food")
        self.btn_essentials = QPushButton("Essentials")
        self.btn_beverages = QPushButton("Beverages")

        # Style the category buttons
        self.setup_category_buttons()

        search_filter_row.addWidget(self.btn_food)
        search_filter_row.addWidget(self.btn_essentials)
        search_filter_row.addWidget(self.btn_beverages)
        search_filter_row.addStretch()
        left_layout.addLayout(search_filter_row)

        # Item count label
        self.lbl_item_count = QLabel("Showing 0 items")
        self.lbl_item_count.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            margin-left: 5px; 
            font-style: italic;
            font-family: {FONT_FAMILY};
        """)
        left_layout.addWidget(self.lbl_item_count)
        left_layout.addSpacing(10)

        # Scroll area for product grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{ 
                border: none; 
                background-color: transparent;
                font-family: {FONT_FAMILY};
            }}
            QScrollBar:vertical {{ 
                border: none; 
                background: #F0F0F0; 
                width: 14px; 
                border-radius: 7px;
            }}
            QScrollBar::handle:vertical {{ 
                background: {COMPLEMENTARY_COLORS['primary']}; 
                min-height: 30px; 
                border-radius: 7px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ 
                height: 0px; 
            }}
        """)

        # Grid for product cards
        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background-color: transparent;")
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(5, 5, 5, 5)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.grid_widget.setLayout(self.grid_layout)
        scroll.setWidget(self.grid_widget)
        left_layout.addWidget(scroll)

        # Right side - shopping cart
        right_container = QFrame()
        right_container.setFixedWidth(380)
        right_container.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['light']}; 
            border-left: 1px solid #ddd;
            font-family: {FONT_FAMILY};
        """)
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(20, 30, 20, 30)
        right_container.setLayout(right_layout)

        # Cart header
        self.lbl_cart = QLabel("Cart(0)")
        self.lbl_cart.setFont(QFont(FONT_FAMILY, 18, QFont.Weight.Bold))
        self.lbl_cart.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background-color: transparent;")
        right_layout.addWidget(self.lbl_cart)
        right_layout.addSpacing(10)

        # Cart table
        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Total", "Unit Price", "Product ID"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.setColumnHidden(3, True)  # Hide unit price column
        self.cart_table.setColumnHidden(4, True)  # Hide product ID column
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setShowGrid(False)
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.cart_table.setStyleSheet(f"""
            QTableWidget {{ 
                border: none; 
                background-color: transparent; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-size: 13px; 
                outline: 0;
                font-family: {FONT_FAMILY};
            }}
            QHeaderView::section {{ 
                background-color: transparent; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-weight: bold; 
                border: none;
            }}
            QTableWidget::item {{ 
                border-bottom: 1px solid #eee; 
                padding: 5px;
            }}
            QTableWidget::item:selected {{ 
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                color: {COMPLEMENTARY_COLORS['dark']};
            }}
        """)
        right_layout.addWidget(self.cart_table)

        # + and - buttons for quantity
        qty_layout = QHBoxLayout()
        qty_layout.addStretch()
        self.btn_minus = QPushButton("-")
        self.btn_plus = QPushButton("+")
        for b in [self.btn_minus, self.btn_plus]:
            b.setFixedSize(40, 40)
            b.setStyleSheet(f"""
                QPushButton {{ 
                    background-color: #E2E8F0; 
                    border-radius: 20px; 
                    font-weight: bold; 
                    font-size: 18px; 
                    color: {COMPLEMENTARY_COLORS['dark']};
                    font-family: {FONT_FAMILY};
                }}
                QPushButton:hover {{ 
                    background-color: #CBD5E0; 
                    border: 2px solid {COMPLEMENTARY_COLORS['primary']};
                }}
            """)
        qty_layout.addWidget(self.btn_minus)
        qty_layout.addSpacing(20)
        qty_layout.addWidget(self.btn_plus)
        right_layout.addLayout(qty_layout)

        # View transactions button
        self.btn_history = QPushButton("📋 View Today's Transactions")
        self.btn_history.setFixedHeight(35)
        self.btn_history.setStyleSheet(f"""
            QPushButton {{
                background-color: #4D93F4;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: #3E76C3;
                border: 2px solid white;
            }}
        """)
        self.btn_history.clicked.connect(self.show_history_requested.emit)
        right_layout.addWidget(self.btn_history)

        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: #ccc;")
        right_layout.addWidget(line)
        right_layout.addSpacing(10)

        # Calculation area (subtotal, cash, change)
        calc_layout = QGridLayout()
        calc_layout.setSpacing(10)
        self.lbl_grand_total = QLabel("Total Sale: ₱ 0.00")
        self.lbl_grand_total.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
        self.lbl_grand_total.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; margin-bottom: 10px;")
        calc_layout.addWidget(self.lbl_grand_total, 0, 0, 1, 2)

        # Helper to make calculation rows
        def add_calc_row(row_idx, label_text, value_widget=None):
            lbl = QLabel(label_text)
            lbl.setStyleSheet(f"""
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
            """)
            calc_layout.addWidget(lbl, row_idx, 0)
            if value_widget:
                calc_layout.addWidget(value_widget, row_idx, 1)
            else:
                val = QLabel("₱ 0.00")
                val.setAlignment(Qt.AlignmentFlag.AlignRight)
                val.setStyleSheet(f"""
                    color: {COMPLEMENTARY_COLORS['dark']};
                    font-family: {FONT_FAMILY};
                """)
                calc_layout.addWidget(val, row_idx, 1)
                return val

        self.lbl_subtotal = add_calc_row(1, "Subtotal:")
        self.input_cash = QLineEdit()
        self.input_cash.setPlaceholderText("Amount Received")
        self.input_cash.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.input_cash.setStyleSheet(f"""
            padding: 5px; 
            border: 1px solid #ccc; 
            border-radius: 5px; 
            color: {COMPLEMENTARY_COLORS['dark']}; 
            background-color: white;
            font-family: {FONT_FAMILY};
        """)
        add_calc_row(2, "Cash Received:", self.input_cash)
        self.lbl_change = add_calc_row(3, "Change:")
        right_layout.addLayout(calc_layout)
        right_layout.addSpacing(20)

        # Clear and Checkout buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.btn_clear = QPushButton("Clear Cart")
        self.btn_clear.setFixedHeight(50)
        self.btn_clear.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['primary']}; 
            color: white; 
            font-weight: bold; 
            border-radius: 10px; 
            font-size: 16px;
            font-family: {FONT_FAMILY};
        """)
        self.btn_checkout = QPushButton("Checkout")
        self.btn_checkout.setObjectName("Checkout")
        self.btn_checkout.setFixedHeight(50)
        self.btn_checkout.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['secondary']}; 
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-weight: bold; 
            border-radius: 10px; 
            font-size: 16px;
            font-family: {FONT_FAMILY};
        """)
        btn_row.addWidget(self.btn_clear, 1)
        btn_row.addWidget(self.btn_checkout, 1)
        right_layout.addLayout(btn_row)

        layout.addWidget(left_container, 70)
        layout.addWidget(right_container, 30)

    def setup_category_buttons(self):
        """Make category buttons look nice and work properly"""

        btn_style = f"""
               QPushButton {{ 
                   background-color: {COMPLEMENTARY_COLORS['primary']}; 
                   color: white; 
                   border-radius: 8px; 
                   padding: 10px 20px; 
                   font-weight: bold; 
                   border: 2px solid {COMPLEMENTARY_COLORS['primary']};
                   font-family: {FONT_FAMILY};
                   font-size: 14px;
                   min-width: 100px;
                   min-height: 40px;
               }}
               QPushButton:hover {{ 
                   border: 2px solid white;
               }}
               QPushButton:pressed {{
                   background-color: {COMPLEMENTARY_COLORS['accent2']};
               }}
           """

        self.btn_food.setStyleSheet(btn_style)
        self.btn_essentials.setStyleSheet(btn_style)
        self.btn_beverages.setStyleSheet(btn_style)

        self.btn_food.setVisible(True)
        self.btn_essentials.setVisible(True)
        self.btn_beverages.setVisible(True)

        self.btn_food.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_essentials.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_beverages.setCursor(Qt.CursorShape.PointingHandCursor)

    def add_product_button(self, name, price, stock, row, col, icon_pixmap=None):
        """Add a product card to the grid at specific row and column"""
        card = ProductCard(name, price, stock, icon_pixmap)
        self.grid_layout.addWidget(card, row, col)
        return card

    def clear_grid(self):
        """Remove all product cards from the grid"""
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def update_item_count(self, count):
        """
        Update how many items are showing
        count: Number of products visible
        """
        self.lbl_item_count.setText(f"Showing {count} items")

    def update_cart_header(self, count):
        """
        Update cart header with item count
        count: How many items in cart
        """
        self.lbl_cart.setText(f"Cart({count})")


class InventoryPage(QWidget):
    """
    Inventory page for managing products
    Add, edit, delete, and view all items
    """

    # Signals for inventory actions
    item_add_requested = pyqtSignal(dict)
    item_edit_requested = pyqtSignal(int, dict)
    item_delete_requested = pyqtSignal(int)
    refresh_requested = pyqtSignal()

    def __init__(self):
        """Make inventory page"""
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        self.setLayout(layout)

        # Page header
        header = QLabel("Inventory Management")
        header.setFont(QFont(FONT_FAMILY, 24, QFont.Weight.Bold))
        header.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background-color: transparent;")
        layout.addWidget(header)
        layout.addSpacing(10)

        # Container for the table
        table_container = QFrame()
        table_container.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['light']}; 
            border-radius: 15px;
            font-family: {FONT_FAMILY};
        """)
        tc_layout = QVBoxLayout()
        table_container.setLayout(tc_layout)

        # Inventory table
        self.inv_table = QTableWidget(0, 7)
        self.inv_table.setHorizontalHeaderLabels(
            ["No", "ID", "Item Name", "Category", "Price", "Stock", "Expiry/Status"])
        self.inv_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.inv_table.setColumnWidth(0, 50)
        self.inv_table.setColumnHidden(1, True)  # Hide the ID column
        self.inv_table.setColumnWidth(6, 140)

        self.inv_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.inv_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.inv_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.inv_table.setStyleSheet(f"""
            QTableWidget {{ 
                background-color: transparent; 
                border: none; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                outline: 0;
                font-family: {FONT_FAMILY};
            }} 
            QHeaderView::section {{ 
                background-color: transparent; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-weight: bold; 
                border-bottom: 2px solid #ccc;
            }}
            QTableWidget::item {{ 
                padding: 5px;
            }}
            QTableWidget::item:selected {{ 
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                color: {COMPLEMENTARY_COLORS['dark']};
            }}
        """)
        self.inv_table.verticalHeader().setVisible(False)
        tc_layout.addWidget(self.inv_table)

        layout.addWidget(table_container)
        layout.addSpacing(20)

        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        btn_layout.setSpacing(15)

        # Helper to make action buttons
        def create_action_btn(text, color, slot):
            btn = QPushButton(text)
            btn.setFixedSize(150, 50)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{ 
                    background-color: {color}; 
                    border-radius: 10px; 
                    color: {'black' if color == COMPLEMENTARY_COLORS['secondary'] else 'white'}; 
                    font-weight: bold; 
                    font-size: 16px;
                    font-family: {FONT_FAMILY};
                }}
                QPushButton:hover {{ 
                    border: 2px solid white;
                }}
            """)
            btn.clicked.connect(slot)
            return btn

        self.btn_add = create_action_btn("Add Item", COMPLEMENTARY_COLORS['primary'], self.handle_add)
        self.btn_edit = create_action_btn("Edit Item", COMPLEMENTARY_COLORS['accent1'], self.handle_edit)
        self.btn_delete = create_action_btn("Delete Item", COMPLEMENTARY_COLORS['secondary'], self.handle_delete)
        self.btn_refresh = create_action_btn("Refresh", COMPLEMENTARY_COLORS['accent2'], self.handle_refresh)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_refresh)
        layout.addLayout(btn_layout)

    def add_row(self, db_id, name, category, price, stock, expiry_date):
        """
        Add a product row to the table
        db_id: Database ID (hidden)
        name: Product name
        category: Food/Beverages/etc
        price: Price
        stock: How many in stock
        expiry_date: When it expires (or None)
        """
        row = self.inv_table.rowCount()
        self.inv_table.insertRow(row)
        self.inv_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))  # Row number
        self.inv_table.setItem(row, 1, QTableWidgetItem(str(db_id)))  # Hidden ID
        self.inv_table.setItem(row, 2, QTableWidgetItem(str(name)))  # Name
        self.inv_table.setItem(row, 3, QTableWidgetItem(str(category)))  # Category
        self.inv_table.setItem(row, 4, QTableWidgetItem(f"₱ {price:.2f}"))  # Price with peso sign

        # Stock - color red if low
        stock_item = QTableWidgetItem(str(stock))
        if stock < 5:
            stock_item.setForeground(QColor(COMPLEMENTARY_COLORS['danger']))
            stock_item.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        self.inv_table.setItem(row, 5, stock_item)

        # Expiry date or "Non-Perishable"
        if expiry_date:
            exp_item = QTableWidgetItem(str(expiry_date))
        else:
            exp_item = QTableWidgetItem("Non-Perishable")
            exp_item.setForeground(QColor(COMPLEMENTARY_COLORS['dark']))
        self.inv_table.setItem(row, 6, exp_item)

    def clear_table(self):
        """Clear all rows from table"""
        self.inv_table.setRowCount(0)

    def handle_add(self):
        """When Add Item button is clicked"""
        dialog = ItemDetailsDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.item_add_requested.emit(data)

    def handle_edit(self):
        """When Edit Item button is clicked"""
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to edit.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())

        # Check if item is perishable
        expiry_text = self.inv_table.item(row_idx, 6).text()
        is_perishable = expiry_text != "Non-Perishable"

        # Get current data to show in dialog
        current_data = {
            "name": self.inv_table.item(row_idx, 2).text(),
            "category": self.inv_table.item(row_idx, 3).text(),
            "price": self.inv_table.item(row_idx, 4).text().replace("₱ ", ""),
            "stock": self.inv_table.item(row_idx, 5).text(),
            "is_perishable": is_perishable,
            "expiry": expiry_text if is_perishable else None
        }

        dialog = ItemDetailsDialog(self, current_data)
        if dialog.exec():
            new_data = dialog.get_data()
            self.item_edit_requested.emit(item_id, new_data)

    def handle_delete(self):
        """When Delete Item button is clicked"""
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to delete.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())
        item_name = self.inv_table.item(row_idx, 2).text()

        # Ask for confirmation
        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete '{item_name}'?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.item_delete_requested.emit(item_id)

    def handle_refresh(self):
        """When Refresh button is clicked"""
        self.refresh_requested.emit()


class ReportsPage(QWidget):
    """
    Reports page for owners to see sales data
    Shows charts, tables, and can export PDFs
    """

    def __init__(self):
        """Make reports page"""
        super().__init__()
        self.setStyleSheet(f"""
            background-color: #FFFFFF; 
            font-family: {FONT_FAMILY};
        """)
        self.setup_ui()

    def setup_ui(self):
        """Build all the UI for reports page"""
        main_scroll = QScrollArea(self)
        main_scroll.setWidgetResizable(True)
        main_scroll.setFrameShape(QFrame.Shape.NoFrame)

        content_widget = QWidget()
        self.main_layout = QVBoxLayout(content_widget)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(25)

        main_scroll.setWidget(content_widget)

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(main_scroll)

        # Page header with title and export button
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        lbl_title = QLabel("Reports & Analytics")
        lbl_title.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
        lbl_title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none;")

        lbl_date = QLabel(f"As of {QDate.currentDate().toString('MMMM dd, yyyy')}")
        lbl_date.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 11px; border: none;")

        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_date)

        # Export PDF button
        self.btn_export = QPushButton("📊 Generate Report")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export.setFixedSize(150, 40)
        self.btn_export.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                border: none; 
                border-radius: 8px; 
                color: white; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
                font-size: 13px;
            }}
            QPushButton:hover {{ 
                background-color: {COMPLEMENTARY_COLORS['accent1']}; 
                border: 2px solid white;
                color: white;
            }}
            QPushButton:pressed {{
                background-color: {COMPLEMENTARY_COLORS['accent2']};
                color: white;
            }}
        """)
        self.btn_export.clicked.connect(self.show_export_dialog)

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(self.btn_export)
        self.main_layout.addLayout(header)

        # KPI Cards (Monthly Revenue, Projected Sales, etc.)
        self.kpi_labels = {}
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(20)

        kpis = [
            ("Monthly Revenue", "₱ 0.00", COMPLEMENTARY_COLORS['primary'], "Actual vs Target"),
            ("Projected Sales", "₱ 0.00", COMPLEMENTARY_COLORS['accent1'], "End of Month Est."),
            ("Avg. Basket", "₱ 0.00", COMPLEMENTARY_COLORS['accent2'], "Per Customer"),
            ("Top Category", "---", COMPLEMENTARY_COLORS['accent3'], "Best Performer")
        ]

        # Make each KPI card
        for i, (title, val, col, sub) in enumerate(kpis):
            card = self.create_kpi_card(title, val, col, sub)
            kpi_grid.addWidget(card, 0, i)

        self.main_layout.addLayout(kpi_grid)

        # Goals Section with progress bars
        goals_frame = QFrame()
        goals_frame.setStyleSheet(f"""
            QFrame {{
                background-color: white; 
                border: 1px solid #E5E7EB; 
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)

        goals_main_layout = QVBoxLayout(goals_frame)
        goals_main_layout.setContentsMargins(20, 20, 20, 20)
        goals_main_layout.setSpacing(15)

        goals_title = QLabel("Sales Goals Progress")
        goals_title.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        goals_title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none; margin-bottom: 5px;")
        goals_main_layout.addWidget(goals_title)

        goals_subtitle = QLabel("Track your daily, monthly, and yearly sales targets")
        goals_subtitle.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; font-size: 12px; border: none; margin-bottom: 15px;")
        goals_main_layout.addWidget(goals_subtitle)

        goals_grid = QGridLayout()
        goals_grid.setSpacing(20)

        # Daily goal card
        daily_goal = self.create_goal_card(
            "📅 Daily Goal",
            "₱ 2,000 Target",
            COMPLEMENTARY_COLORS['primary']
        )
        self.daily_prog = daily_goal['progress']
        self.lbl_daily_pct = daily_goal['percentage']
        self.lbl_daily_value = daily_goal['value']
        goals_grid.addWidget(daily_goal['card'], 0, 0)

        # Monthly goal card
        monthly_goal = self.create_goal_card(
            "📈 Monthly Goal",
            "₱ 50,000 Target",
            COMPLEMENTARY_COLORS['accent1']
        )
        self.monthly_prog = monthly_goal['progress']
        self.lbl_monthly_pct = monthly_goal['percentage']
        self.lbl_monthly_value = monthly_goal['value']
        goals_grid.addWidget(monthly_goal['card'], 0, 1)

        # Yearly goal card
        yearly_goal = self.create_goal_card(
            "📊 Yearly Goal",
            "₱ 600,000 Target",
            COMPLEMENTARY_COLORS['accent2']
        )
        self.yearly_prog = yearly_goal['progress']
        self.lbl_yearly_pct = yearly_goal['percentage']
        self.lbl_yearly_value = yearly_goal['value']
        goals_grid.addWidget(yearly_goal['card'], 0, 2)

        goals_main_layout.addLayout(goals_grid)

        # Status message about goals
        self.lbl_goal_status = QLabel("On track to hit daily target")
        self.lbl_goal_status.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 11px; 
            font-style: italic; 
            background: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        self.lbl_goal_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        goals_main_layout.addWidget(self.lbl_goal_status)

        self.main_layout.addWidget(goals_frame)

        # Charts Section (bar chart and categories)
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)

        # Bar chart container
        chart_container = QFrame()
        chart_container.setStyleSheet(f"""
            QFrame {{
                background-color: white; 
                border: 1px solid #E5E7EB; 
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)
        chart_container.setMinimumWidth(400)

        chart_container_layout = QVBoxLayout(chart_container)
        chart_container_layout.setContentsMargins(20, 20, 20, 20)

        chart_title = QLabel("Top Selling Products")
        chart_title.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        chart_title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none; margin-bottom: 10px;")
        chart_container_layout.addWidget(chart_title)

        self.bar_chart = SimpleBarChart()
        chart_container_layout.addWidget(self.bar_chart)

        charts_layout.addWidget(chart_container, 65)

        # Category performance container
        category_container = QFrame()
        category_container.setStyleSheet(f"""
            QFrame {{
                background-color: white; 
                border: 1px solid #E5E7EB; 
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)
        category_container.setMinimumWidth(300)

        category_container_layout = QVBoxLayout(category_container)
        category_container_layout.setContentsMargins(20, 20, 20, 20)

        category_title = QLabel("Category Performance")
        category_title.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        category_title.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none; margin-bottom: 10px;")
        category_container_layout.addWidget(category_title)

        self.category_layout = QVBoxLayout()
        category_container_layout.addLayout(self.category_layout)

        charts_layout.addWidget(category_container, 35)
        self.main_layout.addLayout(charts_layout)

        # Performance Table (top products)
        tbl_frame, tbl_frame_layout = self.create_section_frame("Recent Performance")
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Product Name", "Status", "Price", "Sold"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setFrameShape(QFrame.Shape.NoFrame)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setMinimumHeight(200)

        self.table.setStyleSheet(f"""
            QTableWidget {{ 
                background-color: white; 
                border: none;
                font-family: {FONT_FAMILY};
            }}
            QTableWidget::item {{ 
                padding: 8px; 
                border-bottom: 1px solid #F3F4F6; 
                color: {COMPLEMENTARY_COLORS['dark']};
            }}
            QHeaderView::section {{ 
                background-color: #F9FAFB; 
                padding: 6px; 
                border: none; 
                font-weight: bold; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-size: 11px; 
                text-transform: uppercase;
            }}
        """)

        # Setup table columns
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # Name stretches
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Status fixed
        self.table.setColumnWidth(1, 100)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Price fixed
        self.table.setColumnWidth(2, 100)
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Sold fixed
        self.table.setColumnWidth(3, 80)

        tbl_frame_layout.addWidget(self.table)
        self.main_layout.addWidget(tbl_frame)

    def show_export_dialog(self):
        """Show the dialog to choose report type"""
        dialog = ExportReportDialog(self)
        if dialog.exec():
            self.export_pdf_report(
                dialog.get_report_type(),
                dialog.get_date(),
                dialog.get_month(),
                dialog.get_year(),
                dialog.get_start_month(),
                dialog.get_end_month()
            )

    def export_pdf_report(self, report_type, date, month, year, start_month=1, end_month=12):
        """
        Make and save a PDF report
        report_type: Daily, Monthly, or Yearly
        date: For daily reports
        month: For monthly reports
        year: For reports
        start_month, end_month: For yearly range
        """
        try:
            main_window = self.window()
            if not main_window or not hasattr(main_window, 'controller'):
                QMessageBox.critical(self, "Error", "Cannot access system controller.")
                return

            controller = main_window.controller

            # Show progress dialog
            progress = QProgressDialog("Generating PDF Report...", "Cancel", 0, 100, self)
            progress.setWindowTitle("Report Generation")
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setMinimumDuration(0)
            progress.setFixedSize(450, 150)
            progress.setStyleSheet(f"""
                QProgressDialog {{
                    background-color: white;
                    font-family: {FONT_FAMILY};
                }}
                QLabel {{
                    color: {COMPLEMENTARY_COLORS['dark']};
                    font-size: 14px;
                    font-weight: bold;
                    padding: 12px;
                }}
                QPushButton {{
                    background-color: #6B7280;
                    color: white;
                    border-radius: 6px;
                    padding: 8px 16px;
                    min-width: 80px;
                }}
                QProgressBar {{
                    border: 2px solid #D1D5DB;
                    border-radius: 6px;
                    text-align: center;
                    background-color: #F3F4F6;
                    min-height: 25px;
                }}
                QProgressBar::chunk {{
                    background-color: {COMPLEMENTARY_COLORS['primary']};
                    border-radius: 4px;
                }}
            """)

            progress.setValue(10)
            QApplication.processEvents()

            # Generate the right type of PDF
            pdf = None
            filename = ""

            try:
                if report_type == "Daily Report":
                    progress.setLabelText("📅 Generating daily report...")
                    QApplication.processEvents()

                    date_str = date.strftime('%Y-%m-%d')
                    pdf = controller.repository.generate_daily_report_pdf(date_str)
                    filename = f"Daily_Report_{date_str}"

                elif report_type == "Monthly Report":
                    progress.setLabelText("📊 Generating monthly report...")
                    QApplication.processEvents()

                    # Make year-month string like "2024-01"
                    year_month_str = f"{year}-{month:02d}"

                    pdf = controller.repository.generate_monthly_report_pdf(year_month_str)
                    filename = f"Monthly_Report_{year_month_str}"

                elif report_type == "Yearly Report":
                    from datetime import date as date_obj, timedelta

                    # Create date range
                    start_date = date_obj(year, start_month, 1)

                    if end_month == 12:
                        end_date = date_obj(year, 12, 31)
                    else:
                        next_month = date_obj(year, end_month + 1, 1)
                        end_date = next_month - timedelta(days=1)

                    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

                    if start_month == 1 and end_month == 12:
                        progress.setLabelText(f"📈 Generating yearly report for {year}...")
                        filename = f"Yearly_Report_{year}"
                    else:
                        start_name = month_names[start_month - 1]
                        end_name = month_names[end_month - 1]
                        progress.setLabelText(f"📈 Generating {start_name}-{end_name} {year}...")
                        filename = f"Report_{year}_{start_name}_to_{end_name}"

                    QApplication.processEvents()

                    pdf = controller.repository.generate_yearly_report_pdf_with_range(
                        year, start_date, end_date
                    )

                else:
                    raise ValueError(f"Unknown report type: {report_type}")

                progress.setValue(70)
                progress.setLabelText("💾 Preparing to save...")
                QApplication.processEvents()

                if not pdf:
                    raise Exception("PDF generation returned None")

            except Exception as e:
                progress.close()
                QMessageBox.critical(
                    self,
                    "Generation Error",
                    f"Failed to generate PDF report.\n\nError: {str(e)}"
                )
                return

            # Ask where to save
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"CartiMart_{filename}.pdf",
                "PDF Files (*.pdf);;All Files (*)"
            )

            if not file_path:
                progress.close()
                return

            if not file_path.lower().endswith('.pdf'):
                file_path += '.pdf'

            try:
                progress.setLabelText("💾 Saving PDF file...")
                progress.setValue(90)
                QApplication.processEvents()

                pdf.output(file_path)

                progress.setValue(100)
                QApplication.processEvents()

                QMessageBox.information(
                    self,
                    "✅ Success",
                    f"PDF report saved successfully!\n\n"
                    f"File: {os.path.basename(file_path)}\n"
                    f"Location: {os.path.dirname(file_path)}"
                )

                # Try to open the PDF
                self.open_pdf_file(file_path)

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Save Error",
                    f"Failed to save PDF file.\n\nError: {str(e)}"
                )

            progress.close()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"An unexpected error occurred.\n\nError: {str(e)}"
            )

    def open_pdf_file(self, file_path):
        """Try to open PDF with default viewer"""
        try:
            import subprocess
            import sys

            if sys.platform == "win32":
                os.startfile(file_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", file_path])
            else:
                subprocess.run(["xdg-open", file_path])
        except Exception as e:
            pass  # If can't open, just ignore

    def create_goal_card(self, title, target_text, color):
        """
        Make a goal progress card
        title: Card title with emoji
        target_text: Target description
        color: Theme color
        """
        card = QFrame()
        card.setMinimumWidth(180)
        card.setFixedHeight(130)

        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)

        # Title with emoji
        title_layout = QHBoxLayout()
        title_parts = title.split()
        emoji = title_parts[0]
        text = " ".join(title_parts[1:])

        icon = QLabel(emoji)
        icon.setStyleSheet(f"color: {color}; font-size: 16px; border: none; background: transparent;")

        lbl_title = QLabel(text)
        lbl_title.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            font-weight: 600; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)

        title_layout.addWidget(icon)
        title_layout.addWidget(lbl_title)
        title_layout.addStretch()
        layout.addLayout(title_layout)

        # Target label
        lbl_target = QLabel(target_text)
        lbl_target.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        lbl_target.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; background: transparent; border: none;")
        layout.addWidget(lbl_target)

        # Value label (current amount)
        lbl_value = QLabel("₱ 0.00")
        lbl_value.setFont(QFont(FONT_FAMILY, 14, QFont.Weight.Bold))
        lbl_value.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        layout.addWidget(lbl_value)

        # Progress bar
        prog_bar = GradientProgressBar()
        prog_bar.setFixedHeight(15)
        prog_bar.setRange(0, 100)
        prog_bar.setValue(0)
        prog_bar.setFormat("%p%")
        layout.addWidget(prog_bar)

        # Percentage label
        lbl_pct = QLabel("0%")
        lbl_pct.setStyleSheet(f"""
            color: {color}; 
            font-size: 10px; 
            font-weight: bold; 
            background: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        lbl_pct.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl_pct)

        return {
            'card': card,
            'progress': prog_bar,
            'percentage': lbl_pct,
            'value': lbl_value
        }

    def create_category_widget(self, category, value, color, percentage):
        """
        Make a widget showing category performance
        category: Category name
        value: Revenue amount
        color: Left border color
        percentage: Percentage of total
        """
        widget = QFrame()
        widget.setFixedHeight(50)
        widget.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-left: 4px solid {color};
                border-radius: 4px;
                font-family: {FONT_FAMILY};
            }}
        """)

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(10, 5, 10, 5)

        lbl_category = QLabel(category)
        lbl_category.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            font-weight: 600; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)
        layout.addWidget(lbl_category)
        layout.addStretch()

        lbl_value = QLabel(value)
        lbl_value.setStyleSheet(f"""
            color: {color}; 
            font-size: 12px; 
            font-weight: bold; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)
        layout.addWidget(lbl_value)

        lbl_pct = QLabel(percentage)
        lbl_pct.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 11px; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)
        layout.addWidget(lbl_pct)

        return widget

    def create_section_frame(self, title):
        """
        Make a framed section with title
        title: Section title
        """
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: white; 
                border: 1px solid #E5E7EB; 
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        lbl = QLabel(title)
        lbl.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        lbl.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none; margin-bottom: 10px;")
        layout.addWidget(lbl)
        return frame, layout

    def create_kpi_card(self, title, value, color, subtitle):
        """
        Make a KPI card
        title: Card title
        value: Main value
        color: Background color
        subtitle: Subtitle text
        """
        card = QFrame()
        card.setMinimumWidth(180)
        card.setFixedHeight(110)

        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border: 1px solid #E5E7EB;
                border-radius: 8px;
                font-family: {FONT_FAMILY};
            }}
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(2)

        h_layout = QHBoxLayout()
        icon = QLabel("●")
        icon.setStyleSheet(f"color: white; font-size: 16px; border: none; background: transparent;")

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-size: 12px; 
            font-weight: 600; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)

        h_layout.addWidget(icon)
        h_layout.addWidget(lbl_title)
        h_layout.addStretch()
        layout.addLayout(h_layout)

        lbl_val = QLabel(value)
        lbl_val.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        lbl_val.setStyleSheet(f"color: {COMPLEMENTARY_COLORS['dark']}; border: none; background: transparent;")
        layout.addWidget(lbl_val)

        lbl_sub = QLabel(subtitle)
        lbl_sub.setStyleSheet(f"""
            color: #E0F2FE; 
            font-size: 10px; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)
        layout.addWidget(lbl_sub)

        self.kpi_labels[title] = lbl_val
        return card

    def update_financial_summary(self, monthly_sales, analytics_data):
        """
        Update all the reports page with new data
        monthly_sales: Sales this month
        analytics_data: Other data like top products
        """
        try:
            # Get data from analytics
            if analytics_data and isinstance(analytics_data, dict):
                top_products = analytics_data.get('top_products', [])
                category_data = analytics_data.get('category_data', {})
                transaction_count = analytics_data.get('transaction_count', 0)
            else:
                top_products = []
                category_data = {}
                transaction_count = 0

            # =====================================================
            # CALCULATE ALL METRICS
            # =====================================================

            # 1. Monthly Revenue (actual vs target)
            monthly_target = 50000  # Target: ₱50,000/month
            monthly_actual = monthly_sales
            monthly_progress = (monthly_actual / monthly_target * 100) if monthly_target > 0 else 0
            monthly_status = f"{monthly_progress:.0f}% of target"

            # 2. Projected Sales (end of month estimate)
            from datetime import datetime
            today = datetime.now()
            days_in_month = (today.replace(month=today.month % 12 + 1, day=1) -
                             today.replace(day=1)).days if today.month < 12 else 31
            day_of_month = today.day
            days_remaining = days_in_month - day_of_month

            # Calculate daily average and project
            daily_avg = monthly_actual / day_of_month if day_of_month > 0 else 0
            projected_sales = monthly_actual + (daily_avg * days_remaining)
            projected_status = f"Based on {day_of_month} days"

            # 3. Average Basket (per customer/transaction)
            avg_basket = monthly_actual / transaction_count if transaction_count > 0 else 0
            avg_basket_status = f"{transaction_count} transactions"

            # 4. Top Category
            top_category = "---"
            top_category_status = "No sales"
            if category_data:
                # Find category with highest revenue
                sorted_categories = sorted(
                    category_data.items(),
                    key=lambda x: x[1].get('revenue', 0),
                    reverse=True
                )
                if sorted_categories:
                    top_category = sorted_categories[0][0]
                    top_revenue = sorted_categories[0][1].get('revenue', 0)
                    top_category_status = f"₱{top_revenue:,.0f} revenue"

            # =====================================================
            # UPDATE KPI CARDS
            # =====================================================

            if "Monthly Revenue" in self.kpi_labels:
                self.kpi_labels["Monthly Revenue"].setText(f"₱ {monthly_actual:,.2f}")
                # Find and update the subtitle label in the same card
                card = self.kpi_labels["Monthly Revenue"].parent()
                for child in card.findChildren(QLabel):
                    if "Actual vs Target" in child.text() or "of target" in child.text():
                        child.setText(monthly_status)
                        break

            if "Projected Sales" in self.kpi_labels:
                self.kpi_labels["Projected Sales"].setText(f"₱ {projected_sales:,.2f}")
                card = self.kpi_labels["Projected Sales"].parent()
                for child in card.findChildren(QLabel):
                    if "End of Month" in child.text() or "Based on" in child.text():
                        child.setText(projected_status)
                        break

            if "Avg. Basket" in self.kpi_labels:
                self.kpi_labels["Avg. Basket"].setText(f"₱ {avg_basket:,.2f}")
                card = self.kpi_labels["Avg. Basket"].parent()
                for child in card.findChildren(QLabel):
                    if "Per Customer" in child.text() or "transactions" in child.text():
                        child.setText(avg_basket_status)
                        break

            if "Top Category" in self.kpi_labels:
                self.kpi_labels["Top Category"].setText(str(top_category))
                card = self.kpi_labels["Top Category"].parent()
                for child in card.findChildren(QLabel):
                    if "Best Performer" in child.text() or "revenue" in child.text():
                        child.setText(top_category_status)
                        break

            # =====================================================
            # UPDATE GOAL PROGRESS BARS
            # =====================================================

            # Daily goal (₱2,000 target)
            daily_target = 2000
            daily_actual = daily_avg
            daily_pct = int((daily_actual / daily_target) * 100) if daily_target > 0 else 0

            self.lbl_daily_pct.setText(f"{min(100, daily_pct)}%")
            self.daily_prog.setValue(min(100, daily_pct))
            self.lbl_daily_value.setText(f"₱ {daily_actual:,.2f}")

            # Update progress bar color
            daily_color = self.get_progress_color(daily_pct)
            self.update_progress_bar_style(self.daily_prog, daily_color)

            # Monthly goal (₱50,000 target)
            monthly_pct = int((monthly_actual / monthly_target) * 100) if monthly_target > 0 else 0

            self.lbl_monthly_pct.setText(f"{min(100, monthly_pct)}%")
            self.monthly_prog.setValue(min(100, monthly_pct))
            self.lbl_monthly_value.setText(f"₱ {monthly_actual:,.2f}")

            monthly_color = self.get_progress_color(monthly_pct)
            self.update_progress_bar_style(self.monthly_prog, monthly_color)

            # Yearly goal (₱600,000 target)
            yearly_target = 600000
            yearly_actual = monthly_actual * 12  # Simple projection
            yearly_pct = int((yearly_actual / yearly_target) * 100) if yearly_target > 0 else 0

            self.lbl_yearly_pct.setText(f"{min(100, yearly_pct)}%")
            self.yearly_prog.setValue(min(100, yearly_pct))
            self.lbl_yearly_value.setText(f"₱ {yearly_actual:,.2f}")

            yearly_color = self.get_progress_color(yearly_pct)
            self.update_progress_bar_style(self.yearly_prog, yearly_color)

            # Update goal status message
            self.update_goal_status_message(daily_pct, monthly_pct, yearly_pct)

            # =====================================================
            # UPDATE CATEGORY PERFORMANCE
            # =====================================================

            if category_data:
                self.update_category_performance(category_data)

            # =====================================================
            # UPDATE BAR CHART AND TABLE
            # =====================================================

            if top_products:
                # Prepare chart data
                chart_data = []
                for product in top_products[:5]:  # Top 5 products
                    if isinstance(product, dict):
                        name = product.get('name', 'Unknown')
                        revenue = product.get('revenue', 0)
                        chart_data.append((name, revenue))
                    elif isinstance(product, (list, tuple)) and len(product) >= 2:
                        chart_data.append((str(product[0]), float(product[1])))

                if chart_data:
                    self.update_bar_graph_with_prices(chart_data)

            # Make sure UI updates
            self.update()
            self.repaint()
            QApplication.processEvents()

        except Exception as e:
            pass  # If error, just skip updating

    def get_progress_color(self, percentage):
        """
        Choose progress bar color based on percentage
        percentage: How full (0-100)
        """
        if percentage >= 75:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent1']}, stop:1 #2E5892)"
        elif percentage >= 50:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent2']}, stop:1 #3667AB)"
        else:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['primary']}, stop:1 #4584DC)"

    def update_progress_bar_style(self, progress_bar, color):
        """
        Update progress bar with new color
        progress_bar: The progress bar widget
        color: New gradient color
        """
        progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COMPLEMENTARY_COLORS['dark']};
                border-radius: 7px;
                text-align: center;
                color: {COMPLEMENTARY_COLORS['dark']};
                font-weight: bold;
                background-color: {COMPLEMENTARY_COLORS['light']};
                font-family: {FONT_FAMILY};
                font-size: 9px;
            }}
            QProgressBar::chunk {{
                border-radius: 5px;
                background: {color};
            }}
        """)

    def update_goal_status_message(self, daily_pct, monthly_pct, yearly_pct):
        """
        Update the status message based on goal progress
        daily_pct: Daily goal percentage
        monthly_pct: Monthly goal percentage
        yearly_pct: Yearly goal percentage
        """
        if daily_pct >= 100 and monthly_pct >= 100 and yearly_pct >= 100:
            status = "🎯 ALL GOALS EXCEEDED! Excellent performance!"
        elif daily_pct >= 100:
            status = "✅ Daily goal achieved! Keep up the momentum."
        elif monthly_pct >= 75:
            status = "📈 Monthly goal on track! Almost there."
        elif yearly_pct >= 50:
            status = "📊 Yearly goal progressing well."
        elif daily_pct >= 50:
            status = "⚡ Good daily progress! Keep going."
        else:
            status = "📝 Working towards daily target. Stay focused!"

        self.lbl_goal_status.setText(status)

    def update_bar_graph_with_prices(self, top_items):
        """
        Update the bar chart with product data
        top_items: List of (name, revenue) or (name, revenue, quantity)
        """
        try:
            clean_data = []

            if top_items:
                for item in top_items[:5]:  # Show top 5
                    try:
                        if isinstance(item, (list, tuple)):
                            if len(item) == 2:
                                name, revenue = item
                                clean_data.append((str(name), float(revenue)))
                            elif len(item) == 3:
                                name, qty, revenue = item
                                clean_data.append((str(name), float(revenue), int(qty)))
                        elif isinstance(item, dict):
                            name = item.get('name', 'Unknown')
                            revenue = item.get('revenue', 0)
                            quantity_sold = item.get('quantity_sold', 0)
                            clean_data.append((str(name), float(revenue), int(quantity_sold)))
                    except Exception:
                        continue

            # Update chart with just name and revenue
            if clean_data:
                chart_data = []
                for item in clean_data:
                    if len(item) == 2:
                        name, revenue = item
                        chart_data.append((name, revenue))
                    elif len(item) == 3:
                        name, revenue, qty = item
                        chart_data.append((name, revenue))

                if chart_data:
                    self.bar_chart.set_data(chart_data)

                    # Update the table with detailed info
                    table_data = []
                    for item in clean_data:
                        if len(item) == 2:
                            name, revenue = item
                            table_data.append([name, "In Stock", f"₱ {revenue:,.2f}", "N/A"])
                        elif len(item) == 3:
                            name, revenue, qty = item
                            table_data.append([name, "In Stock", f"₱ {revenue:,.2f}", str(qty)])

                    self.update_table_data(table_data)
            else:
                # Clear the table if no data
                self.table.setRowCount(0)

        except Exception:
            pass

    def update_table_data(self, data):
        """
        Update the performance table with data
        data: List of [name, status, price, sold]
        """
        try:
            self.table.setRowCount(len(data))

            for i, row_data in enumerate(data):
                try:
                    if len(row_data) >= 4:
                        name, status, price, sold = row_data[:4]

                        # Name
                        name_item = QTableWidgetItem(str(name))
                        self.table.setItem(i, 0, name_item)

                        # Status with color
                        status_item = QTableWidgetItem(str(status))
                        if status == "In Stock":
                            status_item.setForeground(QColor("#10B981"))  # Green
                        elif status == "Low Stock":
                            status_item.setForeground(QColor("#F59E0B"))  # Yellow
                        elif status == "Out of Stock":
                            status_item.setForeground(QColor("#EF4444"))  # Red
                        self.table.setItem(i, 1, status_item)

                        # Price
                        price_item = QTableWidgetItem(str(price))
                        self.table.setItem(i, 2, price_item)

                        # Sold
                        sold_item = QTableWidgetItem(str(sold))
                        self.table.setItem(i, 3, sold_item)

                except Exception:
                    continue

            self.table.viewport().update()

        except Exception:
            pass

    def update_category_performance(self, category_data):
        """
        Update category performance display
        category_data: Category sales data
        """
        try:
            # Clear old widgets
            for i in reversed(range(self.category_layout.count())):
                widget = self.category_layout.itemAt(i).widget()
                if widget is not None:
                    widget.deleteLater()

            # Sort by revenue (highest first)
            sorted_categories = sorted(category_data.items(),
                                       key=lambda x: x[1].get('revenue', 0),
                                       reverse=True)

            total_revenue = sum(data.get('revenue', 0) for data in category_data.values())

            # Colors for different categories
            category_colors = {
                "Food": COMPLEMENTARY_COLORS['primary'],
                "Beverages": COMPLEMENTARY_COLORS['accent1'],
                "Essentials": COMPLEMENTARY_COLORS['accent2'],
                "Other": COMPLEMENTARY_COLORS['accent3']
            }

            # Create category widgets
            for category, data in sorted_categories:
                revenue = data.get('revenue', 0)
                items_sold = data.get('items_sold', 0)

                percentage = (revenue / total_revenue * 100) if total_revenue > 0 else 0

                color = category_colors.get(category, COMPLEMENTARY_COLORS['dark'])
                value_text = f"₱ {revenue:,.2f}"
                percentage_text = f"{percentage:.1f}%"

                category_label = f"{category} ({items_sold} sold)"

                widget = self.create_category_widget(category_label, value_text, color, percentage_text)
                self.category_layout.addWidget(widget)

            self.category_layout.addStretch()

        except Exception:
            pass


# ==========================================
# MAIN WINDOW
# ==========================================

class MainSystemView(QWidget):
    """
    Main window of the app with sidebar and pages
    This is what you see after logging in
    """

    def __init__(self):
        """Make main window"""
        super().__init__()
        self.setWindowTitle("CartiMart System")

        # Set window icon
        self.set_window_icon()

        # Window size
        self.resize(1200, 800)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet(f"""
            QWidget {{ 
                background-color: white;
                font-family: {FONT_FAMILY};
            }} 
            QToolTip {{ 
                background-color: #ffffff; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                border: 1px solid #cccccc; 
                padding: 5px; 
                border-radius: 3px; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
            }}
            QMessageBox {{ 
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
            QMessageBox QLabel {{ 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
            }}
            QFrame {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
        """)

        # Main layout (sidebar + content)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        # Sidebar on left
        sidebar = QWidget()
        sidebar.setFixedWidth(140)
        sidebar.setStyleSheet(f"""
            background-color: {COMPLEMENTARY_COLORS['secondary']};
            font-family: {FONT_FAMILY};
        """)
        s_layout = QVBoxLayout()
        s_layout.setContentsMargins(0, 0, 0, 0)
        s_layout.setSpacing(0)
        sidebar.setLayout(s_layout)

        # Logo at top of sidebar
        logo_container = QWidget()
        logo_container.setFixedSize(140, 120)
        logo_container.setStyleSheet("background-color: transparent;")
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(10, 10, 10, 10)
        logo_layout.setSpacing(5)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Try to load logo image
        base_dir = os.path.dirname(os.path.abspath(__file__))
        filenames = ["logoo.png", "logo.png", "logo.jpg"]

        search_dirs = [
            os.path.join(base_dir, "icons"),
            os.path.join(base_dir, "View", "icons"),
            os.path.join(base_dir, "..", "icons"),
            os.path.join(os.getcwd(), "icons"),
        ]

        logo_found = False
        final_path = None

        # Search for logo file
        for directory in search_dirs:
            for filename in filenames:
                full_path = os.path.join(directory, filename)
                if os.path.exists(full_path):
                    final_path = full_path
                    break
            if final_path:
                break

        # Load and display logo
        if final_path:
            try:
                pixmap = QPixmap(final_path)
                if not pixmap.isNull():
                    # Resize logo to fit
                    original_width = pixmap.width()
                    original_height = pixmap.height()
                    max_width = 100
                    max_height = 80

                    width_ratio = max_width / original_width
                    height_ratio = max_height / original_height
                    scale_ratio = min(width_ratio, height_ratio)

                    scaled_width = int(original_width * scale_ratio)
                    scaled_height = int(original_height * scale_ratio)

                    scaled_pixmap = pixmap.scaled(
                        scaled_width, scaled_height,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )

                    # Center the logo
                    final_pixmap = QPixmap(max_width, max_height)
                    final_pixmap.fill(Qt.GlobalColor.transparent)

                    painter = QPainter(final_pixmap)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
                    x_offset = (max_width - scaled_width) // 2
                    y_offset = (max_height - scaled_height) // 2
                    painter.drawPixmap(x_offset, y_offset, scaled_pixmap)
                    painter.end()

                    logo_label.setPixmap(final_pixmap)
                    logo_found = True
            except Exception:
                pass

        # If no logo found, show text
        if not logo_found:
            logo_label.setText("🛒\nCartiMart")
            logo_label.setStyleSheet(f"""
                color: {COMPLEMENTARY_COLORS['dark']}; 
                font-weight: bold; 
                font-size: 14px; 
                border: none;
                font-family: {FONT_FAMILY};
            """)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_layout.addWidget(logo_label)

        logo_text = QLabel("")
        logo_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_text.setStyleSheet(f"""
            color: {COMPLEMENTARY_COLORS['dark']}; 
            font-weight: bold; 
            font-size: 12px; 
            margin-top: 5px;
            font-family: {FONT_FAMILY};
        """)
        logo_layout.addWidget(logo_text)

        s_layout.addWidget(logo_container)
        s_layout.addSpacing(20)

        # Sidebar button style - Changed to border hover only
        btn_style = f"""
            QPushButton {{ 
                background-color: #F9DB00;
                border: none; 
                border-bottom: 1px solid #6B8FE0;
                font-family: {FONT_FAMILY};
                color: {COMPLEMENTARY_COLORS['dark']};
            }} 
            QPushButton:hover {{ 
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
            }} 
            QToolTip {{ 
                background-color: white; 
                color: {COMPLEMENTARY_COLORS['dark']}; 
                border: 1px solid #ccc; 
                padding: 5px;
                font-family: {FONT_FAMILY};
            }}
        """

        # Helper to make icon buttons
        def create_icon_button(tooltip_text, icon_path):
            btn = QPushButton("")
            btn.setFixedSize(140, 120)
            btn.setStyleSheet(btn_style)
            btn.setToolTip(tooltip_text)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # Try to load icon
            possible_paths = [
                icon_path,
                f"View/{icon_path}",
                os.path.join(os.path.dirname(__file__), icon_path),
                os.path.join(os.getcwd(), icon_path),
                os.path.join(os.path.dirname(__file__), "..", icon_path),
                os.path.join(os.getcwd(), "View", icon_path),
            ]

            icon_loaded = False
            for path in possible_paths:
                if os.path.exists(path):
                    try:
                        icon = QIcon(path)
                        if not icon.isNull():
                            btn.setIcon(icon)
                            btn.setIconSize(QSize(60, 60))
                            icon_loaded = True
                            return btn
                    except Exception:
                        pass

            # Emoji fallback if no icon
            if "dashboard" in icon_path.lower():
                btn.setText("📊")
            elif "pos" in icon_path.lower():
                btn.setText("💰")
            elif "inventory" in icon_path.lower():
                btn.setText("📦")
            elif "reports" in icon_path.lower():
                btn.setText("📈")

            btn.setStyleSheet(btn_style + f" font-size: 40px; font-family: {FONT_FAMILY};")
            return btn

        # Create sidebar buttons
        self.btn_dash = create_icon_button("Dashboard - Overview", "icons/dashboard.png")
        self.btn_pos = create_icon_button("Point of Sale", "icons/pos.png")
        self.btn_inv = create_icon_button("Inventory - Manage Items", "icons/reports.png")
        self.btn_rep = create_icon_button("Reports - View Sales", "icons/inventory.png")

        s_layout.addWidget(self.btn_dash)
        s_layout.addWidget(self.btn_pos)
        s_layout.addWidget(self.btn_inv)
        s_layout.addWidget(self.btn_rep)

        # Add spacer before logout
        s_layout.addStretch()
        spacer = QWidget()
        spacer.setFixedHeight(20)
        spacer.setStyleSheet("background-color: transparent;")
        s_layout.addWidget(spacer)

        # Logout button at bottom - Changed to text button
        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setFixedSize(140, 60)
        self.btn_logout.setStyleSheet(f"""
            QPushButton {{ 
                background-color: #172C49;
                color: white; 
                border: none; 
                font-family: {FONT_FAMILY};
                font-weight: bold;
                font-size: 14px;
            }} 
            QPushButton:hover {{ 
                border: 2px solid white;
            }} 
        """)
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)

        s_layout.addWidget(self.btn_logout)
        main_layout.addWidget(sidebar)

        # Stacked widget for pages (like tabs but cooler)
        self.stack = QStackedWidget()
        self.page_dash = DashboardPage()
        self.page_pos = PosPage()
        self.page_inv = InventoryPage()
        self.page_rep = ReportsPage()

        self.stack.addWidget(self.page_dash)
        self.stack.addWidget(self.page_pos)
        self.stack.addWidget(self.page_inv)
        self.stack.addWidget(self.page_rep)
        main_layout.addWidget(self.stack)

        # Connect sidebar buttons to change pages
        self.btn_dash.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_pos.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_inv.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_rep.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        # Center window on screen
        self.center_on_screen()

    def set_window_icon(self):
        """Set the window icon (small image in top-left)"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "logoo.png")

        if os.path.exists(icon_path):
            try:
                icon_pixmap = QPixmap(icon_path)
                if not icon_pixmap.isNull():
                    # Make icons for different sizes
                    icon_32 = icon_pixmap.scaled(32, 32,
                                                 Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation)
                    icon_64 = icon_pixmap.scaled(64, 64,
                                                 Qt.AspectRatioMode.KeepAspectRatio,
                                                 Qt.TransformationMode.SmoothTransformation)

                    window_icon = QIcon()
                    window_icon.addPixmap(icon_32)
                    window_icon.addPixmap(icon_64)

                    self.setWindowIcon(window_icon)
            except Exception:
                pass

    def center_on_screen(self):
        """Put window in middle of screen"""
        screen_geometry = self.screen().availableGeometry()
        window_geometry = self.frameGeometry()

        center_x = screen_geometry.center().x() - (window_geometry.width() // 2)
        center_y = screen_geometry.center().y() - (window_geometry.height() // 2)

        self.move(center_x, center_y)
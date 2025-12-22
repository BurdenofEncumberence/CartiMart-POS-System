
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
from datetime import datetime

import os

# ==========================================
# APPLICATION STYLE CONSTANTS
# ==========================================

# Primary color scheme
BASE_COLOR = "#4D93F4"
COMPLEMENTARY_COLORS = {
    "primary": "#4D93F4",  # Main blue color
    "secondary": "#75BCD9",  # Accent yellow
    "accent1": "#3E76C3",  # Darker blue
    "accent2": "#3667AB",  # Even darker blue
    "accent3": "#2E5892",  # Darkest blue
    "success": "#3667AB",  # Success messages
    "warning": "#3E76C3",  # Warning messages
    "danger": "#EF4444",  # Error messages
    "light": "#F0F4FF",  # Light background
    "dark": "#172C49"  # Dark text
}

# Application font
FONT_FAMILY = "Doppio One"


# ==========================================
# DIALOG WINDOWS
# ==========================================

class ItemDetailsDialog(QDialog):
    """
    Dialog for adding or editing inventory items.
    Handles both perishable and non-perishable products.
    """

    def __init__(self, parent=None, item_data=None):
        """
        Initialize item details dialog

        Args:
            parent: Parent widget
            item_data: Existing item data for editing, None for new items
        """
        super().__init__(parent)
        self.setWindowTitle("Item Details")
        self.setFixedSize(400, 350)
        self.setStyleSheet(f"""
            background-color: white; 
            color: black;
            font-family: {FONT_FAMILY};
        """)

        # Main layout
        layout = QVBoxLayout()
        form_layout = QFormLayout()

        # Input fields
        self.inp_name = QLineEdit()
        self.inp_category = QComboBox()
        self.inp_category.addItems(["Food", "Beverages", "Essentials", "Other"])

        self.inp_price = QDoubleSpinBox()
        self.inp_price.setMaximum(100000)
        self.inp_price.setPrefix("₱ ")

        self.inp_stock = QSpinBox()
        self.inp_stock.setMaximum(10000)

        self.inp_expiry = QDateEdit()
        self.inp_expiry.setDate(QDate.currentDate())
        self.inp_expiry.setCalendarPopup(True)
        self.inp_expiry.setEnabled(False)

        self.inp_type = QComboBox()
        self.inp_type.addItems(["Non-Perishable", "Perishable"])
        self.inp_type.currentIndexChanged.connect(self.toggle_expiry)

        # Populate fields if editing existing item
        if item_data:
            self.inp_name.setText(item_data['name'])
            self.inp_category.setCurrentText(item_data['category'])
            self.inp_price.setValue(float(item_data['price']))
            self.inp_stock.setValue(int(item_data['stock']))

            if item_data.get('is_perishable', False):
                self.inp_type.setCurrentText("Perishable")
                self.inp_expiry.setEnabled(True)
                if item_data.get('expiry'):
                    self.inp_expiry.setDate(QDate.fromString(item_data['expiry'], "yyyy-MM-dd"))
            else:
                self.inp_type.setCurrentText("Non-Perishable")

        # Add fields to form layout
        form_layout.addRow("Item Name:", self.inp_name)
        form_layout.addRow("Category:", self.inp_category)
        form_layout.addRow("Price:", self.inp_price)
        form_layout.addRow("Stock Qty:", self.inp_stock)
        form_layout.addRow("Type:", self.inp_type)
        form_layout.addRow("Expiry Date:", self.inp_expiry)
        layout.addLayout(form_layout)

        # Action buttons
        btn_box = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_cancel = QPushButton("Cancel")
        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        # Style buttons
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
        """Enable or disable expiry date field based on product type"""
        is_perishable = self.inp_type.currentText() == "Perishable"
        self.inp_expiry.setEnabled(is_perishable)

    def get_data(self):
        """
        Get data from input fields

        Returns:
            Dictionary containing all item data
        """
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
    Dialog for selecting report parameters - FIXED VISIBILITY VERSION
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Generate Report")
        self.setFixedSize(500, 640)  # ✅ Even taller
        self.setStyleSheet(f"""
            QDialog {{
                background-color: #FFFFFF;
                font-family: {FONT_FAMILY};
            }}
            QLabel {{
                color: #111827;
                font-family: {FONT_FAMILY};
                background: transparent;
                font-size: 13px;
            }}
            QComboBox {{
                color: #111827;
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
                border-top: 6px solid #111827;
                width: 0;
                height: 0;
            }}
            QComboBox QAbstractItemView {{
                color: #111827;
                background-color: #FFFFFF;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: #FFFFFF;
                border: 2px solid #D1D5DB;
                padding: 5px;
            }}
            QSpinBox {{
                color: #111827;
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
                color: #111827;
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
                border-top: 6px solid #111827;
                width: 0;
                height: 0;
            }}
            /* Calendar popup styling */
            QCalendarWidget {{
                background-color: white;
            }}
            QCalendarWidget QToolButton {{
                color: #111827;
                background-color: white;
                font-size: 12px;
                font-weight: bold;
            }}
            QCalendarWidget QMenu {{
                color: #111827;
                background-color: white;
            }}
            QCalendarWidget QSpinBox {{
                color: #111827;
                background-color: white;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: white;
            }}
            QCalendarWidget QAbstractItemView {{
                color: #111827;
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

        # Title
        title = QLabel("📊 Generate PDF Report")
        title.setFont(QFont(FONT_FAMILY, 19, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827; padding-bottom: 10px; font-size: 19px;")
        layout.addWidget(title)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #E5E7EB; max-height: 2px;")
        layout.addWidget(line)
        layout.addSpacing(10)

        # Report type
        type_label = QLabel("Report Type:")
        type_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
        layout.addWidget(type_label)

        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems(["Daily Report", "Monthly Report", "Yearly Report"])
        self.report_type_combo.currentTextChanged.connect(self.update_ui)
        layout.addWidget(self.report_type_combo)
        layout.addSpacing(15)

        # ==========================================
        # DAILY REPORT FRAME
        # ==========================================
        self.date_frame = QFrame()
        date_frame_layout = QVBoxLayout(self.date_frame)
        date_frame_layout.setContentsMargins(0, 0, 0, 0)
        date_frame_layout.setSpacing(10)

        date_label = QLabel("Select Date:")
        date_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
        date_frame_layout.addWidget(date_label)

        self.date_selector = QDateEdit()
        self.date_selector.setDate(QDate.currentDate())
        self.date_selector.setCalendarPopup(True)
        self.date_selector.setDisplayFormat("MMMM dd, yyyy")
        date_frame_layout.addWidget(self.date_selector)
        layout.addWidget(self.date_frame)

        # ==========================================
        # MONTHLY REPORT FRAME
        # ==========================================
        self.month_frame = QFrame()
        self.month_frame.setVisible(False)
        month_frame_layout = QVBoxLayout(self.month_frame)
        month_frame_layout.setContentsMargins(0, 0, 0, 0)
        month_frame_layout.setSpacing(10)

        month_label = QLabel("Select Month:")
        month_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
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
        month_year_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
        month_frame_layout.addWidget(month_year_label)

        self.month_year_spin = QSpinBox()
        self.month_year_spin.setRange(2020, QDate.currentDate().year())
        self.month_year_spin.setValue(QDate.currentDate().year())
        month_frame_layout.addWidget(self.month_year_spin)

        layout.addWidget(self.month_frame)

        # ==========================================
        # YEARLY REPORT FRAME
        # ==========================================
        self.year_frame = QFrame()
        self.year_frame.setVisible(False)
        year_frame_layout = QVBoxLayout(self.year_frame)
        year_frame_layout.setContentsMargins(0, 0, 0, 0)
        year_frame_layout.setSpacing(10)

        # Year selection
        year_label = QLabel("Select Year:")
        year_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
        year_frame_layout.addWidget(year_label)

        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, QDate.currentDate().year())
        self.year_spin.setValue(QDate.currentDate().year())
        year_frame_layout.addWidget(self.year_spin)

        year_frame_layout.addSpacing(12)

        # Date range section
        range_label = QLabel("📅 Date Range (Optional):")
        range_label.setStyleSheet("color: #111827; font-weight: bold; font-size: 14px;")
        year_frame_layout.addWidget(range_label)

        # Start month
        start_label = QLabel("From Month:")
        start_label.setStyleSheet("color: #374151; font-size: 12px;")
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
        end_label.setStyleSheet("color: #374151; font-size: 12px;")
        year_frame_layout.addWidget(end_label)

        self.end_month_combo = QComboBox()
        self.end_month_combo.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.end_month_combo.setCurrentIndex(11)
        year_frame_layout.addWidget(self.end_month_combo)

        layout.addWidget(self.year_frame)

        # Info label
        self.info_label = QLabel("📅 Select a date for the daily report")
        self.info_label.setStyleSheet("""
            color: #374151; 
            font-size: 12px; 
            font-style: italic;
            padding: 14px;
            background-color: #F9FAFB;
            border-radius: 6px;
            border: 1px solid #E5E7EB;
        """)
        layout.addWidget(self.info_label)

        layout.addStretch()

        # Buttons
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
        """Update UI based on report type"""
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
# CUSTOM WIDGETS
# ==========================================

class DashboardCard(QFrame):
    """
    Interactive card widget for dashboard display.
    Shows key metrics with click functionality.
    """

    clicked = pyqtSignal()

    def __init__(self, title, value, color, subtitle="", subtitle_color="gray"):
        """
        Initialize dashboard card

        Args:
            title: Card title
            value: Main value to display
            color: Background color
            subtitle: Subtitle text
            subtitle_color: Subtitle text color
        """
        super().__init__()
        self.setStyleSheet(f"""
            DashboardCard {{
                background-color: {color}; 
                border-radius: 15px;
                font-family: {FONT_FAMILY};
            }}
            DashboardCard:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
                background-color: #2C38A1;  
            }}
        """)
        self.setFixedSize(180, 180)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 20, 15, 20)
        self.setLayout(layout)

        # Title label
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(f"""
            color: #141313; 
            font-size: 12px; 
            font-weight: bold; 
            background-color: transparent;
            font-family: {FONT_FAMILY};
        """)
        lbl_title.setWordWrap(True)
        lbl_title.setMaximumWidth(150)
        layout.addWidget(lbl_title)
        layout.addStretch()

        # Main value label
        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet(f"""
            color: #141313; 
            font-size: 24px; 
            font-weight: bold; 
            background-color: transparent;
            font-family: {FONT_FAMILY};
        """)
        self.lbl_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_value.setWordWrap(True)
        layout.addWidget(self.lbl_value)

        # Subtitle label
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
        """Handle mouse click on card"""
        self.clicked.emit()

    def update_data(self, value, subtitle, color=None):
        """
        Update card data - FIXED VERSION

        Args:
            value: New main value
            subtitle: New subtitle text
            color: New subtitle color (optional)
        """
        print(f"  Updating card: value='{value}', subtitle='{subtitle}'")

        try:
            # Update value label
            if self.lbl_value:
                self.lbl_value.setText(value)
                print(f"    Value label updated to: {value}")

            # Update subtitle label
            if self.lbl_sub:
                self.lbl_sub.setText(subtitle)
                print(f"    Subtitle updated to: {subtitle}")

                # Update subtitle color if provided
                if color:
                    self.lbl_sub.setStyleSheet(f"""
                        color: {color}; 
                        font-size: 10px; 
                        font-weight: bold; 
                        background-color: transparent; 
                        margin-top: 5px;
                        font-family: {FONT_FAMILY};
                    """)
                    print(f"    Subtitle color updated to: {color}")

            # Force widget update
            self.update()
            self.repaint()
            print(f"    Card widgets refreshed")

        except Exception as e:
            print(f"    ✗ Error updating card: {e}")


class ProductCard(QFrame):
    """
    Product card for POS interface.
    Displays product information with click-to-add functionality.
    """

    clicked = pyqtSignal()

    def __init__(self, name, price, stock, icon_pixmap=None):
        """
        Initialize product card

        Args:
            name: Product name
            price: Product price
            stock: Current stock
            icon_pixmap: Product image (optional)
        """
        super().__init__()
        self.setFixedSize(185, 200)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        # Determine background color based on stock
        border_color = "#e0e0e0"
        bg_color = "white"
        if stock <= 0:
            bg_color = "#f2f2f2"

        self.setStyleSheet(f"""
            ProductCard {{
                background-color: {bg_color};
                border-radius: 15px;
                border: 1px solid {border_color};
                font-family: {FONT_FAMILY};
            }}
            ProductCard:hover {{
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
                background-color: #2C38A1;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)
        self.setLayout(layout)

        # Product image
        img_label = QLabel()
        img_label.setFixedSize(70, 70)
        img_label.setStyleSheet("background-color: transparent; border: none;")

        if icon_pixmap:
            scaled_pixmap = icon_pixmap.scaled(
                QSize(65, 65),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            img_label.setPixmap(scaled_pixmap)
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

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
            color: #333; 
            background-color: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignLeft)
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
        stock_color = "gray" if stock > 10 else "#D32F2F"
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
        """Handle mouse click on product card"""
        self.clicked.emit()


class GradientProgressBar(QProgressBar):
    """
    Custom progress bar with gradient colors based on percentage.
    Used in reports for goal tracking.
    """

    def __init__(self):
        """Initialize gradient progress bar"""
        super().__init__()
        self.setTextVisible(True)
        self.setMaximumHeight(25)
        self.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COMPLEMENTARY_COLORS['dark']};
                border-radius: 10px;
                text-align: center;
                color: #141313;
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
        Set progress bar color based on percentage

        Args:
            percentage: Progress percentage

        Returns:
            Gradient color string
        """
        if percentage >= 75:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent1']}, stop:1 #2E5892)"
        elif percentage >= 50:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent2']}, stop:1 #3667AB)"
        else:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['primary']}, stop:1 #4584DC)"


class SimpleBarChart(QWidget):
    """
    Simple bar chart widget for displaying sales data.
    Used in reports page for top products visualization.
    """

    def __init__(self):
        """Initialize bar chart widget"""
        super().__init__()
        self.data = []
        self.setMinimumHeight(200)
        self.setMinimumWidth(300)
        self.setMouseTracking(True)

    def set_data(self, data):
        """
        Set chart data

        Args:
            data: List of (name, value) tuples
        """
        self.data = data
        self.update()

    def paintEvent(self, event):
        """Paint the bar chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin_left = 40
        margin_bottom = 40
        margin_top = 30
        margin_right = 20
        graph_w = w - margin_left - margin_right
        graph_h = h - margin_bottom - margin_top

        if not self.data:
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No Data Available")
            return

        # Calculate maximum value for scaling
        max_val = max(d[1] for d in self.data) if self.data else 10
        max_val = int(max_val * 1.1)

        # Setup pens for grid and text
        pen_grid = QPen(QColor("#E5E7EB"), 1, Qt.PenStyle.DashLine)
        pen_text = QPen(QColor("#6B7280"))
        painter.setFont(QFont(FONT_FAMILY))

        # Draw grid and labels
        steps = 4
        for i in range(steps + 1):
            y_ratio = i / steps
            y_pos = margin_top + graph_h - (graph_h * y_ratio)
            value = int(max_val * y_ratio)
            painter.setPen(pen_text)
            painter.drawText(0, int(y_pos) - 5, margin_left - 5, 20,
                             Qt.AlignmentFlag.AlignRight, str(value))
            painter.setPen(pen_grid)
            painter.drawLine(margin_left, int(y_pos), w - margin_right, int(y_pos))

        num_bars = len(self.data)
        if num_bars == 0:
            return

        # Calculate bar dimensions
        total_slots = num_bars
        slot_width = graph_w / total_slots
        bar_width = slot_width * 0.6
        gap = slot_width * 0.2

        bar_color = QColor(COMPLEMENTARY_COLORS['primary'])

        # Draw bars
        for i, (name, val) in enumerate(self.data):
            x_start = margin_left + (i * slot_width) + gap
            bar_height = (val / max_val) * graph_h
            y_start = margin_top + graph_h - bar_height

            rect = QRect(int(x_start), int(y_start), int(bar_width), int(bar_height))
            painter.setBrush(QBrush(bar_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(rect, 4, 4)

            # Draw value label
            painter.setPen(QColor("#111827"))
            painter.drawText(int(x_start - 5), int(y_start - 20), int(bar_width + 10), 20,
                             Qt.AlignmentFlag.AlignCenter, str(val))

            # Draw name label
            painter.setPen(QColor("#4B5563"))
            fm = QFontMetrics(QFont(FONT_FAMILY))
            elided_name = fm.elidedText(name, Qt.TextElideMode.ElideRight, int(bar_width + 20))
            painter.drawText(int(x_start - 10), h - margin_bottom + 5, int(bar_width + 20), 20,
                             Qt.AlignmentFlag.AlignCenter, elided_name)

    def mouseMoveEvent(self, event):
        """Handle mouse move events (for tooltips if needed)"""
        pass


class ReceiptPrinter:
    """Handles receipt generation and printing"""

    @staticmethod
    def generate_receipt_html(transactions, total_amount, cashier_name="Cashier"):
        """Generate HTML receipt with clean design and detailed items"""
        current_date = datetime.now().strftime('%B %d, %Y')
        current_time = datetime.now().strftime('%I:%M %p')

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                @page {{
                    size: A4;
                    margin: 2cm;
                }}
                body {{
                    font-family: 'Arial', sans-serif;
                    max-width: 750px;
                    margin: 0 auto;
                    padding: 30px;
                    background: white;
                    color: #1a1a1a;
                }}
                .header {{
                    text-align: center;
                    border-bottom: 2px solid #000;
                    padding-bottom: 15px;
                    margin-bottom: 20px;
                }}
                .header h1 {{
                    margin: 8px 0;
                    font-size: 28px;
                    font-weight: bold;
                    letter-spacing: 1px;
                }}
                .header p {{
                    margin: 4px 0;
                    font-size: 11px;
                    color: #555;
                }}
                .info {{
                    margin-bottom: 20px;
                    font-size: 11px;
                    padding-bottom: 15px;
                    border-bottom: 1px solid #ddd;
                }}
                .info-row {{
                    display: flex;
                    justify-content: space-between;
                    margin: 5px 0;
                    line-height: 1.6;
                }}
                .info-row strong {{
                    color: #333;
                }}

                /* Transaction Styling */
                .transaction {{
                    margin-bottom: 25px;
                    page-break-inside: avoid;
                    border: 1px solid #e0e0e0;
                    border-radius: 8px;
                    overflow: hidden;
                    background: #fafafa;
                }}
                .transaction-header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 10px 15px;
                    font-weight: bold;
                    font-size: 12px;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                }}
                .transaction-id {{
                    font-size: 11px;
                    opacity: 0.95;
                }}
                .transaction-time {{
                    font-size: 10px;
                    opacity: 0.9;
                }}

                /* Items Table */
                .items-table {{
                    width: 100%;
                    border-collapse: collapse;
                    background: white;
                }}
                .items-table thead {{
                    background: #f5f5f5;
                }}
                .items-table th {{
                    padding: 8px 12px;
                    text-align: left;
                    font-size: 10px;
                    font-weight: bold;
                    color: #555;
                    border-bottom: 2px solid #ddd;
                }}
                .items-table td {{
                    padding: 10px 12px;
                    font-size: 11px;
                    border-bottom: 1px solid #f0f0f0;
                }}
                .items-table tr:last-child td {{
                    border-bottom: none;
                }}
                .items-table .item-name {{
                    color: #1a1a1a;
                    font-weight: 500;
                }}
                .items-table .item-qty {{
                    text-align: center;
                    color: #666;
                    font-weight: bold;
                }}
                .items-table .item-price {{
                    text-align: right;
                    color: #1a1a1a;
                    font-weight: 600;
                }}

                /* Transaction Total */
                .transaction-total {{
                    background: #f9f9f9;
                    padding: 12px 15px;
                    display: flex;
                    justify-content: space-between;
                    font-weight: bold;
                    font-size: 12px;
                    color: #333;
                    border-top: 2px solid #e0e0e0;
                }}

                /* Grand Total Section */
                .grand-total {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 3px double #000;
                }}
                .summary-row {{
                    display: flex;
                    justify-content: space-between;
                    margin: 8px 0;
                    font-size: 12px;
                    color: #555;
                }}
                .total-row {{
                    display: flex;
                    justify-content: space-between;
                    margin-top: 15px;
                    padding-top: 15px;
                    border-top: 2px solid #333;
                    font-size: 18px;
                    font-weight: bold;
                    color: #000;
                }}

                /* Footer */
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #000;
                    font-size: 10px;
                    color: #666;
                }}
                .footer p {{
                    margin: 5px 0;
                }}
                .footer strong {{
                    color: #333;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🛒 CARTIMART</h1>
                <p>Point of Sale System</p>
                <p>Transaction Receipt</p>
            </div>

            <div class="info">
                <div class="info-row">
                    <span><strong>Date:</strong></span>
                    <span>{current_date}</span>
                </div>
                <div class="info-row">
                    <span><strong>Time:</strong></span>
                    <span>{current_time}</span>
                </div>
                <div class="info-row">
                    <span><strong>Cashier:</strong></span>
                    <span>{cashier_name}</span>
                </div>
                <div class="info-row">
                    <span><strong>Total Transactions:</strong></span>
                    <span>{len(transactions)}</span>
                </div>
            </div>
        """

        # Add each transaction with detailed items
        for idx, txn in enumerate(transactions, 1):
            items_text = txn['items']
            txn_time = txn['time']
            txn_id = txn['transaction_id']
            txn_amount = txn['amount']

            html += f"""
            <div class="transaction">
                <div class="transaction-header">
                    <span class="transaction-id">Transaction #{idx}: {txn_id}</span>
                    <span class="transaction-time">⏰ {txn_time}</span>
                </div>

                <table class="items-table">
                    <thead>
                        <tr>
                            <th style="width: 50%;">Item Description</th>
                            <th style="width: 20%; text-align: center;">Qty</th>
                            <th style="width: 30%; text-align: right;">Amount</th>
                        </tr>
                    </thead>
                    <tbody>
            """

            # Parse items from the transaction
            if items_text and items_text != "No items":
                items = items_text.split(", ")

                for item in items:
                    # Extract item name and quantity
                    if " (x" in item:
                        parts = item.rsplit(" (x", 1)
                        item_name = parts[0].strip()
                        qty_str = parts[1].rstrip(")").strip()

                        html += f"""
                        <tr>
                            <td class="item-name">{item_name}</td>
                            <td class="item-qty">× {qty_str}</td>
                            <td class="item-price">{txn_amount}</td>
                        </tr>
                        """
                    else:
                        # Fallback if format is different
                        html += f"""
                        <tr>
                            <td class="item-name">{item.strip()}</td>
                            <td class="item-qty">× 1</td>
                            <td class="item-price">{txn_amount}</td>
                        </tr>
                        """
            else:
                html += f"""
                <tr>
                    <td class="item-name" colspan="3" style="text-align: center; color: #999;">
                        No item details available
                    </td>
                </tr>
                """

            html += f"""
                    </tbody>
                </table>

                <div class="transaction-total">
                    <span>Transaction Subtotal:</span>
                    <span>{txn_amount}</span>
                </div>
            </div>
            """

        # Grand total section
        html += f"""
            <div class="grand-total">
                <div class="summary-row">
                    <span>Number of Transactions:</span>
                    <span>{len(transactions)}</span>
                </div>
                <div class="total-row">
                    <span>TOTAL SALES:</span>
                    <span>₱ {total_amount:,.2f}</span>
                </div>
            </div>

            <div class="footer">
                <p><strong>Thank you for using CartiMart!</strong></p>
                <p>This is an electronically generated receipt</p>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p style="margin-top: 10px;">For inquiries, contact your store manager</p>
            </div>
        </body>
        </html>
        """

        return html

    @staticmethod
    def print_receipt(html_content, parent_widget=None):
        """Print receipt using system print dialog"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))

            dialog = QPrintDialog(printer, parent_widget)
            dialog.setWindowTitle("Print Receipt")

            if dialog.exec() == QPrintDialog.DialogCode.Accepted:
                document = QTextDocument()
                document.setHtml(html_content)
                document.print(printer)
                return True
            return False

        except Exception as e:
            print(f"Error printing receipt: {e}")
            QMessageBox.warning(
                parent_widget,
                "Print Error",
                f"Could not print receipt: {str(e)}"
            )
            return False

    @staticmethod
    def save_receipt_pdf(html_content, filename, parent_widget=None):
        """Save receipt as PDF file"""
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))

            document = QTextDocument()
            document.setHtml(html_content)
            document.print(printer)

            return True

        except Exception as e:
            print(f"Error saving PDF: {e}")
            QMessageBox.warning(
                parent_widget,
                "Save Error",
                f"Could not save PDF: {str(e)}"
            )
            return False


class TransactionHistoryDialog(QDialog):
    """
    Dialog for displaying today's transaction history with print/export capabilities.
    ENHANCED: Now includes print and PDF export buttons
    """

    def __init__(self, parent=None):
        """Initialize transaction history dialog"""
        super().__init__(parent)
        self.setWindowTitle("Today's Transaction History")
        self.setFixedSize(650, 550)  # Slightly wider for buttons
        self.setStyleSheet(f"""
            QDialog {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
        """)

        # Store data for printing
        self.transactions_data = []
        self.total_sales = 0.0
        self.cashier_name = "Cashier"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Title
        title = QLabel(f"Today's Transaction History")
        title.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2D3748; padding: 5px; border-bottom: 2px solid #E2E8F0;")
        layout.addWidget(title)

        # Date label
        self.lbl_date = QLabel("")
        self.lbl_date.setStyleSheet("color: #4A5568; font-size: 12px; margin-top: 10px;")
        layout.addWidget(self.lbl_date)

        # Summary label
        self.lbl_summary = QLabel("")
        self.lbl_summary.setStyleSheet("color: #2D3748; font-size: 12px; margin-bottom: 10px;")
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

        # Transaction table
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
                color: black;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
                outline: 0;
            }}
            QHeaderView::section {{
                background-color: {COMPLEMENTARY_COLORS['light']};
                color: #141313;  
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
                color: black;
            }}
        """)

        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        scroll_area.setWidget(self.table)
        layout.addWidget(scroll_area)

        # Total sales summary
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
        self.lbl_total.setStyleSheet("color: #2D3748;")
        summary_layout.addWidget(self.lbl_total)
        summary_layout.addStretch()
        layout.addWidget(summary_frame)

        # Button layout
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
        Update dialog with transaction data

        Args:
            transactions: List of transaction dictionaries
            total_amount: Total sales amount
            cashier_name: Name of the cashier
        """
        from datetime import datetime

        # Store data for printing/exporting
        self.transactions_data = transactions
        self.total_sales = total_amount
        self.cashier_name = cashier_name

        # Update date
        self.lbl_date.setText(f"Date: {datetime.now().strftime('%B %d, %Y')}")

        # Update summary
        self.lbl_summary.setText(f"Total Transactions: {len(transactions)} | Cashier: {cashier_name}")

        # Update total sales
        self.lbl_total.setText(f"Total Sales Today: ₱ {total_amount:,.2f}")

        # Update table
        self.table.setRowCount(len(transactions))
        for i, transaction in enumerate(transactions):
            self.table.setItem(i, 0, QTableWidgetItem(transaction['time']))
            self.table.setItem(i, 1, QTableWidgetItem(transaction['transaction_id']))
            self.table.setItem(i, 2, QTableWidgetItem(transaction['items']))
            self.table.setItem(i, 3, QTableWidgetItem(transaction['amount']))

    def print_receipt(self):
        """Print receipt using system printer"""
        if not self.transactions_data:
            QMessageBox.warning(self, "No Data", "No transactions to print.")
            return

        # Generate HTML receipt
        html = ReceiptPrinter.generate_receipt_html(
            self.transactions_data,
            self.total_sales,
            self.cashier_name
        )

        # Print
        if ReceiptPrinter.print_receipt(html, self):
            QMessageBox.information(
                self,
                "✅ Print Sent",
                "Receipt has been sent to the printer."
            )

    def export_pdf(self):
        """Export receipt as PDF"""
        if not self.transactions_data:
            QMessageBox.warning(self, "No Data", "No transactions to export.")
            return

        # Get save location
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

            # Generate HTML receipt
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
# MAIN SYSTEM PAGES
# ==========================================

class DashboardPage(QWidget):
    """
    Dashboard page showing system overview and key metrics.
    Provides quick access to sales data, stock alerts, and recent transactions.
    """

    # Signals for card clicks
    sales_card_clicked = pyqtSignal()
    stock_card_clicked = pyqtSignal()
    inventory_card_clicked = pyqtSignal()

    def __init__(self):
        """Initialize dashboard page"""
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        # Page title
        title = QLabel("Dashboard Overview")
        title.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
        title.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(title)

        subtitle = QLabel("System Status")
        subtitle.setFont(QFont(FONT_FAMILY, 12))
        subtitle.setStyleSheet("color: gray; margin-bottom: 10px; background-color: transparent;")
        layout.addWidget(subtitle)
        layout.addSpacing(30)

        # Dashboard cards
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
        lbl_activity.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(lbl_activity)

        # Scroll area for transactions table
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

        # Transactions table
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
                color: black;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                gridline-color: #f3f4f6;
                outline: 0;
            }}
            QHeaderView::section {{
                background-color: {COMPLEMENTARY_COLORS['light']};
                color: "141313";  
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
                color: black;
            }}
        """)

        self.dash_table.verticalHeader().setVisible(False)
        self.dash_table.setShowGrid(False)
        scroll_area.setWidget(self.dash_table)
        layout.addWidget(scroll_area)
        layout.addStretch()


class PosPage(QWidget):
    """
    Point of Sale (POS) page for processing customer transactions.
    Includes product display, shopping cart, and checkout functionality.
    """

    # Signal for transaction history request
    show_history_requested = pyqtSignal()

    def __init__(self):
        """Initialize POS page"""
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # Left panel - Product display
        left_container = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_container.setLayout(left_layout)

        # Page title
        title_pos = QLabel("Point of Sale (POS)")
        title_pos.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
        title_pos.setStyleSheet("color: black; background-color: transparent;")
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
            color: black; 
            background-color: white;
            font-family: {FONT_FAMILY};
        """)
        search_filter_row.addWidget(self.search_input, 60)
        search_filter_row.addSpacing(20)

        # Category filter buttons - WITH FIXED STYLING
        self.btn_food = QPushButton("Food")
        self.btn_essentials = QPushButton("Essentials")
        self.btn_beverages = QPushButton("Beverages")

        # Apply proper styling to category buttons
        self.setup_category_buttons()

        search_filter_row.addWidget(self.btn_food)
        search_filter_row.addWidget(self.btn_essentials)
        search_filter_row.addWidget(self.btn_beverages)
        search_filter_row.addStretch()
        left_layout.addLayout(search_filter_row)

        # Item count label
        self.lbl_item_count = QLabel("Showing 0 items")
        self.lbl_item_count.setStyleSheet(f"""
            color: #7F8C8D; 
            font-size: 12px; 
            margin-left: 5px; 
            font-style: italic;
            font-family: {FONT_FAMILY};
        """)
        left_layout.addWidget(self.lbl_item_count)
        left_layout.addSpacing(10)

        # Product grid scroll area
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

        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background-color: transparent;")
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(5, 5, 5, 5)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.grid_widget.setLayout(self.grid_layout)
        scroll.setWidget(self.grid_widget)
        left_layout.addWidget(scroll)

        # Right panel - Shopping cart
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
        self.lbl_cart.setStyleSheet("color: black; background-color: transparent;")
        right_layout.addWidget(self.lbl_cart)
        right_layout.addSpacing(10)

        # Cart table
        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Total", "Unit Price", "Product ID"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.setColumnHidden(3, True)
        self.cart_table.setColumnHidden(4, True)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setShowGrid(False)
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.cart_table.setStyleSheet(f"""
            QTableWidget {{ 
                border: none; 
                background-color: transparent; 
                color: black; 
                font-size: 13px; 
                outline: 0;
                font-family: {FONT_FAMILY};
            }}
            QHeaderView::section {{ 
                background-color: transparent; 
                color: gray; 
                font-weight: bold; 
                border: none;
            }}
            QTableWidget::item {{ 
                border-bottom: 1px solid #eee; 
                padding: 5px;
            }}
            QTableWidget::item:selected {{ 
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                color: black;
            }}
        """)
        right_layout.addWidget(self.cart_table)

        # Quantity adjustment buttons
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
                    color: black;
                    font-family: {FONT_FAMILY};
                }}
                QPushButton:hover {{ 
                    background-color: #CBD5E0; 
                }}
            """)
        qty_layout.addWidget(self.btn_minus)
        qty_layout.addSpacing(20)
        qty_layout.addWidget(self.btn_plus)
        right_layout.addLayout(qty_layout)

        # Transaction history button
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

        # Calculation area
        calc_layout = QGridLayout()
        calc_layout.setSpacing(10)
        self.lbl_grand_total = QLabel("Total Sale: ₱ 0.00")
        self.lbl_grand_total.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
        self.lbl_grand_total.setStyleSheet("color: black; margin-bottom: 10px;")
        calc_layout.addWidget(self.lbl_grand_total, 0, 0, 1, 2)

        # Helper function to add calculation rows
        def add_calc_row(row_idx, label_text, value_widget=None):
            lbl = QLabel(label_text)
            lbl.setStyleSheet(f"""
                color: #404040; 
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
                    color: black;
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
            color: black; 
            background-color: white;
            font-family: {FONT_FAMILY};
        """)
        add_calc_row(2, "Cash Received:", self.input_cash)
        self.lbl_change = add_calc_row(3, "Change:")
        right_layout.addLayout(calc_layout)
        right_layout.addSpacing(20)

        # Action buttons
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
            color: black; 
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
        """Setup category filter buttons with proper styling and visibility"""

        btn_style = f"""
               QPushButton {{ 
                   background-color: {COMPLEMENTARY_COLORS['primary']}; 
                   color: white; 
                   border-radius: 8px; 
                   padding: 10px 20px; 
                   font-weight: bold; 
                   border: 2px solid {COMPLEMENTARY_COLORS['dark']};
                   font-family: {FONT_FAMILY};
                   font-size: 14px;
                   min-width: 100px;
                   min-height: 40px;
               }}
               QPushButton:hover {{ 
                   background-color: {COMPLEMENTARY_COLORS['accent1']};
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
        card = ProductCard(name, price, stock, icon_pixmap)
        self.grid_layout.addWidget(card, row, col)
        return card

    def clear_grid(self):
        """Clear all product cards from grid"""
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def update_item_count(self, count):
        """
        Update item count display

        Args:
            count: Number of items displayed
        """
        self.lbl_item_count.setText(f"Showing {count} items")

    def update_cart_header(self, count):
        """
        Update cart header with item count

        Args:
            count: Number of items in cart
        """
        self.lbl_cart.setText(f"Cart({count})")


class InventoryPage(QWidget):
    """
    Inventory management page for adding, editing, and deleting products.
    Provides comprehensive stock management functionality.
    """

    # Signals for inventory operations
    item_add_requested = pyqtSignal(dict)
    item_edit_requested = pyqtSignal(int, dict)
    item_delete_requested = pyqtSignal(int)
    refresh_requested = pyqtSignal()

    def __init__(self):
        """Initialize inventory page"""
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        self.setLayout(layout)

        # Page header
        header = QLabel("Inventory Management")
        header.setFont(QFont(FONT_FAMILY, 24, QFont.Weight.Bold))
        header.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(header)
        layout.addSpacing(10)

        # Table container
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
        self.inv_table.setColumnHidden(1, True)
        self.inv_table.setColumnWidth(6, 140)

        self.inv_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.inv_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.inv_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.inv_table.setStyleSheet(f"""
            QTableWidget {{ 
                background-color: transparent; 
                border: none; 
                color: black; 
                outline: 0;
                font-family: {FONT_FAMILY};
            }} 
            QHeaderView::section {{ 
                background-color: transparent; 
                color: black; 
                font-weight: bold; 
                border-bottom: 2px solid #ccc;
            }}
            QTableWidget::item {{ 
                padding: 5px;
            }}
            QTableWidget::item:selected {{ 
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                color: black;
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

        # Helper function to create action buttons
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
                    background-color: {COMPLEMENTARY_COLORS['accent1'] if color != COMPLEMENTARY_COLORS['secondary'] else '#E6DC55'}; 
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
        Add row to inventory table

        Args:
            db_id: Database ID
            name: Product name
            category: Product category
            price: Product price
            stock: Current stock
            expiry_date: Expiry date
        """
        row = self.inv_table.rowCount()
        self.inv_table.insertRow(row)
        self.inv_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.inv_table.setItem(row, 1, QTableWidgetItem(str(db_id)))
        self.inv_table.setItem(row, 2, QTableWidgetItem(str(name)))
        self.inv_table.setItem(row, 3, QTableWidgetItem(str(category)))
        self.inv_table.setItem(row, 4, QTableWidgetItem(f"₱ {price:.2f}"))

        # Color code stock based on quantity
        stock_item = QTableWidgetItem(str(stock))
        if stock < 5:
            stock_item.setForeground(QColor(COMPLEMENTARY_COLORS['danger']))
            stock_item.setFont(QFont(FONT_FAMILY, 10, QFont.Weight.Bold))
        self.inv_table.setItem(row, 5, stock_item)

        # Display expiry date or status
        if expiry_date:
            exp_item = QTableWidgetItem(str(expiry_date))
        else:
            exp_item = QTableWidgetItem("Non-Perishable")
            exp_item.setForeground(QColor(COMPLEMENTARY_COLORS['dark']))
        self.inv_table.setItem(row, 6, exp_item)

    def clear_table(self):
        """Clear all rows from inventory table"""
        self.inv_table.setRowCount(0)

    def handle_add(self):
        """Handle add item button click"""
        dialog = ItemDetailsDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.item_add_requested.emit(data)

    def handle_edit(self):
        """Handle edit item button click"""
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to edit.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())

        # Determine if item is perishable
        expiry_text = self.inv_table.item(row_idx, 6).text()
        is_perishable = expiry_text != "Non-Perishable"

        # Get current data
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
        """Handle delete item button click"""
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to delete.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())
        item_name = self.inv_table.item(row_idx, 2).text()

        # Confirm deletion
        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete '{item_name}'?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.item_delete_requested.emit(item_id)

    def handle_refresh(self):
        """Handle refresh button click"""
        self.refresh_requested.emit()


class ReportsPage(QWidget):
    """
    Reports and analytics page showing sales data, performance metrics,
    and generating PDF reports.
    """

    def __init__(self):
        """Initialize reports page"""
        super().__init__()
        self.setStyleSheet(f"""
            background-color: #FFFFFF; 
            font-family: {FONT_FAMILY};
        """)
        self.setup_ui()

    def setup_ui(self):
        """Setup reports page layout and widgets"""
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

        # Page header
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        lbl_title = QLabel("Reports & Analytics")
        lbl_title.setFont(QFont(FONT_FAMILY, 22, QFont.Weight.Bold))
        lbl_title.setStyleSheet("color: #111827; border: none;")

        lbl_date = QLabel(f"As of {QDate.currentDate().toString('MMMM dd, yyyy')}")
        lbl_date.setStyleSheet("color: #6B7280; font-size: 11px; border: none;")

        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_date)

        # Export button
        self.btn_export = QPushButton("📊 Generate Report")
        self.btn_export.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_export.setFixedSize(150, 40)
        self.btn_export.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                border: none; 
                border-radius: 8px; 
                color: black; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
                font-size: 13px;
            }}
            QPushButton:hover {{ 
                background-color: {COMPLEMENTARY_COLORS['accent1']}; 
                transform: translateY(-1px);
                color: black;
            }}
            QPushButton:pressed {{
                background-color: {COMPLEMENTARY_COLORS['accent2']};
                color: black;
            }}
        """)
        self.btn_export.clicked.connect(self.show_export_dialog)

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(self.btn_export)
        self.main_layout.addLayout(header)

        # KPI Cards
        self.kpi_labels = {}
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(20)

        kpis = [
            ("Monthly Revenue", "₱ 0.00", COMPLEMENTARY_COLORS['primary'], "Actual vs Target"),
            ("Projected Sales", "₱ 0.00", COMPLEMENTARY_COLORS['accent1'], "End of Month Est."),
            ("Avg. Basket", "₱ 0.00", COMPLEMENTARY_COLORS['accent2'], "Per Customer"),
            ("Top Category", "---", COMPLEMENTARY_COLORS['accent3'], "Best Performer")
        ]

        # Create KPI cards
        for i, (title, val, col, sub) in enumerate(kpis):
            card = self.create_kpi_card(title, val, col, sub)
            kpi_grid.addWidget(card, 0, i)

        self.main_layout.addLayout(kpi_grid)

        # Goals Section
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
        goals_title.setStyleSheet("color: #111827; border: none; margin-bottom: 5px;")
        goals_main_layout.addWidget(goals_title)

        goals_subtitle = QLabel("Track your daily, monthly, and yearly sales targets")
        goals_subtitle.setStyleSheet("color: #6B7280; font-size: 12px; border: none; margin-bottom: 15px;")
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

        # Goal status message
        self.lbl_goal_status = QLabel("On track to hit daily target")
        self.lbl_goal_status.setStyleSheet(f"""
            color: #6B7280; 
            font-size: 11px; 
            font-style: italic; 
            background: transparent; 
            border: none;
            font-family: {FONT_FAMILY};
        """)
        self.lbl_goal_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        goals_main_layout.addWidget(self.lbl_goal_status)

        self.main_layout.addWidget(goals_frame)

        # Charts Section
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
        chart_title.setStyleSheet("color: #111827; border: none; margin-bottom: 10px;")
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
        category_title.setStyleSheet("color: #111827; border: none; margin-bottom: 10px;")
        category_container_layout.addWidget(category_title)

        self.category_layout = QVBoxLayout()
        category_container_layout.addLayout(self.category_layout)

        charts_layout.addWidget(category_container, 35)
        self.main_layout.addLayout(charts_layout)

        # Performance Table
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
                color: #374151;
            }}
            QHeaderView::section {{ 
                background-color: #F9FAFB; 
                padding: 6px; 
                border: none; 
                font-weight: bold; 
                color: #6B7280; 
                font-size: 11px; 
                text-transform: uppercase;
            }}
        """)

        # Configure table header
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 100)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 100)
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 80)

        tbl_frame_layout.addWidget(self.table)
        self.main_layout.addWidget(tbl_frame)

    def show_export_dialog(self):
        """Show export report dialog"""
        dialog = ExportReportDialog(self)
        if dialog.exec():
            self.export_pdf_report(
                dialog.get_report_type(),
                dialog.get_date(),
                dialog.get_month(),
                dialog.get_year(),
                dialog.get_start_month(),  # New parameter
                dialog.get_end_month()  # New parameter
            )

    def export_pdf_report(self, report_type, date, month, year, start_month=1, end_month=12):
        """
        Generate and export PDF report - FIXED VERSION

        Args:
            report_type: Type of report (Daily, Monthly, Yearly)
            date: Date for daily report
            month: Month number (1-12) for monthly report
            year: Year for reports
            start_month: Start month for yearly date range (1-12)
            end_month: End month for yearly date range (1-12)
        """
        try:
            print(f"\n=== PDF EXPORT STARTED ===")
            print(f"Report: {report_type}, Year: {year}, Month: {month}, Months: {start_month}-{end_month}")

            main_window = self.window()
            if not main_window or not hasattr(main_window, 'controller'):
                QMessageBox.critical(self, "Error", "Cannot access system controller.")
                return

            controller = main_window.controller

            # Progress dialog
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
                    color: #172C49;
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

            # Generate PDF
            pdf = None
            filename = ""

            try:
                if report_type == "Daily Report":
                    progress.setLabelText("📅 Generating daily report...")
                    QApplication.processEvents()

                    date_str = date.strftime('%Y-%m-%d')
                    pdf = controller.repository.generate_daily_report_pdf(date_str)
                    filename = f"Daily_Report_{date_str}"
                    print(f"✅ Daily report generated for {date_str}")

                elif report_type == "Monthly Report":
                    progress.setLabelText("📊 Generating monthly report...")
                    QApplication.processEvents()

                    # ✅ FIX: Pass year and month as separate arguments
                    print(f"Calling generate_monthly_report_pdf with year={year}, month={month}")

                    # Create the year-month string for filename
                    year_month_str = f"{year}-{month:02d}"

                    # Call the method with the year-month string
                    pdf = controller.repository.generate_monthly_report_pdf(year_month_str)
                    filename = f"Monthly_Report_{year_month_str}"
                    print(f"✅ Monthly report generated for {year_month_str}")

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

                    print(f"Calling generate_yearly_report_pdf_with_range")
                    print(f"  year={year}, start_date={start_date}, end_date={end_date}")

                    pdf = controller.repository.generate_yearly_report_pdf_with_range(
                        year, start_date, end_date
                    )
                    print(f"✅ Yearly report generated")

                else:
                    raise ValueError(f"Unknown report type: {report_type}")

                progress.setValue(70)
                progress.setLabelText("💾 Preparing to save...")
                QApplication.processEvents()

                if not pdf:
                    raise Exception("PDF generation returned None")

            except Exception as e:
                progress.close()
                print(f"❌ Error during PDF generation: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.critical(
                    self,
                    "Generation Error",
                    f"Failed to generate PDF report.\n\nError: {str(e)}"
                )
                return

            # Save PDF
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"CartiMart_{filename}.pdf",
                "PDF Files (*.pdf);;All Files (*)"
            )

            if not file_path:
                progress.close()
                print("User cancelled save dialog")
                return

            if not file_path.lower().endswith('.pdf'):
                file_path += '.pdf'

            try:
                progress.setLabelText("💾 Saving PDF file...")
                progress.setValue(90)
                QApplication.processEvents()

                print(f"Saving PDF to: {file_path}")
                pdf.output(file_path)

                progress.setValue(100)
                QApplication.processEvents()

                print(f"✅ PDF saved successfully")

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
                print(f"❌ Error saving PDF: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.critical(
                    self,
                    "Save Error",
                    f"Failed to save PDF file.\n\nError: {str(e)}"
                )

            progress.close()
            print("=== PDF EXPORT COMPLETE ===\n")

        except Exception as e:
            print(f"❌ Unexpected error in export_pdf_report: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self,
                "Error",
                f"An unexpected error occurred.\n\nError: {str(e)}"
            )

    def open_pdf_file(self, file_path):
        """
        Try to open PDF file with default viewer

        Args:
            file_path: Path to PDF file
        """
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
            print(f"Could not open PDF automatically: {e}")

    def get_controller(self):
        """
        Get controller reference from parent hierarchy

        Returns:
            Controller instance or None
        """
        try:
            parent = self.parent()
            while parent and not hasattr(parent, 'controller'):
                parent = parent.parent()

            if parent and hasattr(parent, 'controller'):
                return parent.controller
            return None
        except:
            return None

    def create_goal_card(self, title, target_text, color):
        """
        Create goal progress card

        Args:
            title: Card title
            target_text: Target description
            color: Theme color

        Returns:
            Dictionary containing card widgets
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

        # Title layout with emoji
        title_layout = QHBoxLayout()
        title_parts = title.split()
        emoji = title_parts[0]
        text = " ".join(title_parts[1:])

        icon = QLabel(emoji)
        icon.setStyleSheet(f"color: {color}; font-size: 16px; border: none; background: transparent;")

        lbl_title = QLabel(text)
        lbl_title.setStyleSheet(f"""
            color: #111827; 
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
        lbl_target.setStyleSheet("color: #111827; background: transparent; border: none;")
        layout.addWidget(lbl_target)

        # Value label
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
        Create category performance widget

        Args:
            category: Category name
            value: Revenue value
            color: Theme color
            percentage: Percentage of total

        Returns:
            Category widget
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
            color: #111827; 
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
            color: #6B7280; 
            font-size: 11px; 
            border: none; 
            background: transparent;
            font-family: {FONT_FAMILY};
        """)
        layout.addWidget(lbl_pct)

        return widget

    def create_section_frame(self, title):
        """
        Create section frame with title

        Args:
            title: Section title

        Returns:
            Tuple of (frame, layout)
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
        lbl.setStyleSheet("color: #111827; border: none; margin-bottom: 10px;")
        layout.addWidget(lbl)
        return frame, layout

    def create_kpi_card(self, title, value, color, subtitle):
        """
        Create KPI card

        Args:
            title: Card title
            value: Main value
            color: Background color
            subtitle: Subtitle text

        Returns:
            KPI card widget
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
            color: #141313; 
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
        lbl_val.setStyleSheet("color: #141313; border: none; background: transparent;")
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

    """
    Fix for Reports Page KPI Cards - Complete Update Method
    Replace update_financial_summary in view_system.py ReportsPage class
    """

    def update_financial_summary(self, monthly_sales, analytics_data):
        """
        Update financial summary display - COMPLETE FIX with all KPIs

        Args:
            monthly_sales: Monthly sales amount
            analytics_data: Dictionary containing analytics data
        """
        print(f"\n=== ReportsPage.update_financial_summary ===")
        print(f"Monthly sales: ₱{monthly_sales:,.2f}")
        print(f"Analytics data keys: {analytics_data.keys() if analytics_data else 'None'}")

        try:
            # Extract data from analytics_data
            if analytics_data and isinstance(analytics_data, dict):
                top_products = analytics_data.get('top_products', [])
                category_data = analytics_data.get('category_data', {})
                transaction_count = analytics_data.get('transaction_count', 0)
            else:
                top_products = []
                category_data = {}
                transaction_count = 0

            print(f"Top products: {len(top_products)}")
            print(f"Categories: {len(category_data)}")
            print(f"Transactions: {transaction_count}")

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

            print(f"\nCalculated KPIs:")
            print(f"  Monthly: ₱{monthly_actual:,.2f} ({monthly_progress:.0f}% of target)")
            print(f"  Projected: ₱{projected_sales:,.2f}")
            print(f"  Avg Basket: ₱{avg_basket:,.2f} ({transaction_count} txns)")
            print(f"  Top Category: {top_category}")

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
                print(f"  ✓ Monthly Revenue updated")

            if "Projected Sales" in self.kpi_labels:
                self.kpi_labels["Projected Sales"].setText(f"₱ {projected_sales:,.2f}")
                card = self.kpi_labels["Projected Sales"].parent()
                for child in card.findChildren(QLabel):
                    if "End of Month" in child.text() or "Based on" in child.text():
                        child.setText(projected_status)
                        break
                print(f"  ✓ Projected Sales updated")

            if "Avg. Basket" in self.kpi_labels:
                self.kpi_labels["Avg. Basket"].setText(f"₱ {avg_basket:,.2f}")
                card = self.kpi_labels["Avg. Basket"].parent()
                for child in card.findChildren(QLabel):
                    if "Per Customer" in child.text() or "transactions" in child.text():
                        child.setText(avg_basket_status)
                        break
                print(f"  ✓ Avg Basket updated")

            if "Top Category" in self.kpi_labels:
                self.kpi_labels["Top Category"].setText(str(top_category))
                card = self.kpi_labels["Top Category"].parent()
                for child in card.findChildren(QLabel):
                    if "Best Performer" in child.text() or "revenue" in child.text():
                        child.setText(top_category_status)
                        break
                print(f"  ✓ Top Category updated: {top_category}")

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
            print(f"  ✓ Daily goal: {daily_pct}% (₱{daily_actual:,.2f}/₱{daily_target:,.2f})")

            # Monthly goal (₱50,000 target)
            monthly_pct = int((monthly_actual / monthly_target) * 100) if monthly_target > 0 else 0

            self.lbl_monthly_pct.setText(f"{min(100, monthly_pct)}%")
            self.monthly_prog.setValue(min(100, monthly_pct))
            self.lbl_monthly_value.setText(f"₱ {monthly_actual:,.2f}")

            monthly_color = self.get_progress_color(monthly_pct)
            self.update_progress_bar_style(self.monthly_prog, monthly_color)
            print(f"  ✓ Monthly goal: {monthly_pct}% (₱{monthly_actual:,.2f}/₱{monthly_target:,.2f})")

            # Yearly goal (₱600,000 target)
            yearly_target = 600000
            yearly_actual = monthly_actual * 12  # Simple projection
            yearly_pct = int((yearly_actual / yearly_target) * 100) if yearly_target > 0 else 0

            self.lbl_yearly_pct.setText(f"{min(100, yearly_pct)}%")
            self.yearly_prog.setValue(min(100, yearly_pct))
            self.lbl_yearly_value.setText(f"₱ {yearly_actual:,.2f}")

            yearly_color = self.get_progress_color(yearly_pct)
            self.update_progress_bar_style(self.yearly_prog, yearly_color)
            print(f"  ✓ Yearly goal: {yearly_pct}% (₱{yearly_actual:,.2f}/₱{yearly_target:,.2f})")

            # Update goal status message
            self.update_goal_status_message(daily_pct, monthly_pct, yearly_pct)

            # =====================================================
            # UPDATE CATEGORY PERFORMANCE
            # =====================================================

            if category_data:
                self.update_category_performance(category_data)
                print(f"  ✓ Category performance updated: {len(category_data)} categories")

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
                    print(f"  ✓ Bar chart updated with {len(chart_data)} products")

            # Force GUI update
            self.update()
            self.repaint()
            QApplication.processEvents()

            print("✓ Reports page updated successfully\n")

        except Exception as e:
            print(f"✗ Error updating reports page: {e}")
            import traceback
            traceback.print_exc()


    def get_progress_color(self, percentage):
        """
        Get progress bar color based on percentage

        Args:
            percentage: Progress percentage

        Returns:
            Gradient color string
        """
        if percentage >= 75:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent1']}, stop:1 #2E5892)"
        elif percentage >= 50:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['accent2']}, stop:1 #3667AB)"
        else:
            return f"qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {COMPLEMENTARY_COLORS['primary']}, stop:1 #4584DC)"

    def update_progress_bar_style(self, progress_bar, color):
        """
        Update progress bar style with new color

        Args:
            progress_bar: Progress bar widget
            color: New gradient color
        """
        progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 2px solid {COMPLEMENTARY_COLORS['dark']};
                border-radius: 7px;
                text-align: center;
                color: #141313;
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
        Update goal status message based on progress

        Args:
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
        Update bar graph with product data - FIXED VERSION

        Args:
            top_items: List of (name, revenue) tuples or dicts
        """
        print(f"\n=== UPDATING BAR GRAPH ===")
        print(f"Raw data received: {top_items}")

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
                                clean_data.append((str(name), float(revenue)))
                        elif isinstance(item, dict):
                            name = item.get('name', 'Unknown')
                            revenue = item.get('revenue', 0)
                            quantity_sold = item.get('quantity_sold', 0)
                            clean_data.append((str(name), float(revenue), int(quantity_sold)))
                    except Exception as e:
                        print(f"  Skipping invalid item: {item}, error: {e}")
                        continue

            print(f"Clean data for chart: {clean_data}")

            # Update chart with just name and revenue for visualization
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
                    print(f"  Bar chart set with {len(chart_data)} items")

                    # Update the table with detailed information
                    table_data = []
                    for item in clean_data:
                        if len(item) == 2:
                            name, revenue = item
                            table_data.append([name, "In Stock", f"₱ {revenue:,.2f}", "N/A"])
                        elif len(item) == 3:
                            name, revenue, qty = item
                            table_data.append([name, "In Stock", f"₱ {revenue:,.2f}", str(qty)])

                    self.update_table_data(table_data)
                    print(f"  Table updated with {len(table_data)} items")
            else:
                print("  No valid data for bar chart")
                # Clear the table
                self.table.setRowCount(0)

        except Exception as e:
            print(f"Error updating bar graph: {e}")
            import traceback
            traceback.print_exc()

    def update_table_data(self, data):
        """
        Update performance table - FIXED VERSION

        Args:
            data: List of lists containing [name, status, price, sold]
        """
        print(f"\n=== UPDATING PERFORMANCE TABLE ===")
        print(f"Table data received: {data}")

        try:
            self.table.setRowCount(len(data))

            for i, row_data in enumerate(data):
                try:
                    if len(row_data) >= 4:
                        name, status, price, sold = row_data[:4]

                        # Name
                        name_item = QTableWidgetItem(str(name))
                        self.table.setItem(i, 0, name_item)

                        # Status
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

                        print(f"  Row {i}: {name} - {status} - {price} - {sold}")

                except Exception as e:
                    print(f"  Error processing row {i}: {row_data}, error: {e}")
                    continue

            self.table.viewport().update()
            print(f"✓ Performance table updated with {len(data)} rows")

        except Exception as e:
            print(f"✗ Error updating table: {e}")
            import traceback
            traceback.print_exc()

    def update_category_performance(self, category_data):
        """
        Update category performance display

        Args:
            category_data: Category performance data
        """
        try:
            # Clear existing widgets
            for i in reversed(range(self.category_layout.count())):
                widget = self.category_layout.itemAt(i).widget()
                if widget is not None:
                    widget.deleteLater()

            # Sort categories by revenue
            sorted_categories = sorted(category_data.items(),
                                       key=lambda x: x[1].get('revenue', 0),
                                       reverse=True)

            total_revenue = sum(data.get('revenue', 0) for data in category_data.values())

            # Define category colors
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

        except Exception as e:
            print(f"Error updating category performance: {e}")


# ==========================================
# MAIN SYSTEM VIEW
# ==========================================

class MainSystemView(QWidget):
    """
    Main application window containing sidebar navigation
    and stacked widget for different pages.
    """

    def __init__(self):
        """Initialize main system window"""
        super().__init__()
        self.setWindowTitle("CartiMart System")

        # Set window icon
        self.set_window_icon()

        # Window setup
        self.resize(1200, 800)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet(f"""
            QWidget {{ 
                background-color: white;
                font-family: {FONT_FAMILY};
            }} 
            QToolTip {{ 
                background-color: #ffffff; 
                color: #404040; 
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
                color: black; 
                font-weight: bold;
                font-family: {FONT_FAMILY};
            }}
            QFrame {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
        """)

        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        # Sidebar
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

        # Logo section
        logo_container = QWidget()
        logo_container.setFixedSize(140, 120)
        logo_container.setStyleSheet("background-color: transparent;")
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(10, 10, 10, 10)
        logo_layout.setSpacing(5)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Load logo image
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
                    # Resize logo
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

        # Fallback text if logo not found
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

        # Sidebar button style
        btn_style = f"""
            QPushButton {{ 
                background-color: #F9DB00;
                border: none; 
                border-bottom: 1px solid #6B8FE0;
                font-family: {FONT_FAMILY};
            }} 
            QPushButton:hover {{ 
                background-color: #36539C;
            }} 
            QToolTip {{ 
                background-color: white; 
                color: #333; 
                border: 1px solid #ccc; 
                padding: 5px;
                font-family: {FONT_FAMILY};
            }}
        """

        # Helper function to create icon buttons
        def create_icon_button(tooltip_text, icon_path):
            btn = QPushButton("")
            btn.setFixedSize(140, 120)
            btn.setStyleSheet(btn_style)
            btn.setToolTip(tooltip_text)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # Search for icon file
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

            # Emoji fallback if icon not found
            if "dashboard" in icon_path.lower():
                btn.setText("📊")
            elif "pos" in icon_path.lower():
                btn.setText("💰")
            elif "inventory" in icon_path.lower():
                btn.setText("📦")
            elif "reports" in icon_path.lower():
                btn.setText("📈")

            btn.setStyleSheet(btn_style + f" font-size: 40px; color: white; font-family: {FONT_FAMILY};")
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

        # Logout button
        self.btn_logout = QPushButton("")
        self.btn_logout.setFixedSize(140, 120)
        self.btn_logout.setStyleSheet(f"""
            QPushButton {{ 
                background-color: #172C49;
                border: none; 
                font-family: {FONT_FAMILY};
            }} 
            QPushButton:hover {{ 
                background-color: #F0F4FF;
            }} 
        """)
        self.btn_logout.setToolTip("Logout - Return to Login Screen")
        self.btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)

        # Load logout icon
        logout_icon_paths = [
            "icons/logout.png",
            "View/icons/logout.png",
            "../icons/logout.png",
            "./icons/logout.png",
            os.path.join(os.path.dirname(__file__), "icons", "logout.png"),
            os.path.join(os.path.dirname(__file__), "..", "icons", "logout.png"),
            os.path.join(os.getcwd(), "icons", "logout.png"),
            os.path.join(os.getcwd(), "View", "icons", "logout.png"),
        ]

        icon_found = False
        for path in logout_icon_paths:
            if os.path.exists(path):
                try:
                    icon = QIcon(path)
                    if not icon.isNull():
                        self.btn_logout.setIcon(icon)
                        self.btn_logout.setIconSize(QSize(50, 50))
                        icon_found = True
                        break
                except Exception:
                    pass

        # Emoji fallback
        if not icon_found:
            self.btn_logout.setText("🚪")
            self.btn_logout.setStyleSheet(
                self.btn_logout.styleSheet() + f" font-size: 40px; color: white; font-family: {FONT_FAMILY};")

        # Logout label
        logout_layout = QVBoxLayout()
        logout_layout.setContentsMargins(0, 0, 0, 0)
        logout_layout.setSpacing(5)

        logout_label = QLabel("Logout")
        logout_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logout_label.setStyleSheet(f"""
            color: white; 
            font-weight: bold; 
            font-size: 12px; 
            margin-top: 5px;
            font-family: {FONT_FAMILY};
        """)

        logout_widget = QWidget()
        logout_widget.setLayout(logout_layout)
        logout_layout.addWidget(self.btn_logout)
        logout_layout.addWidget(logout_label)

        s_layout.addWidget(logout_widget)
        main_layout.addWidget(sidebar)

        # Stacked widget for pages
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

        # Connect sidebar buttons to pages
        self.btn_dash.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_pos.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_inv.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_rep.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        # Center window on screen
        self.center_on_screen()

    def set_window_icon(self):
        """Set window icon from logo file"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "logoo.png")

        if os.path.exists(icon_path):
            try:
                icon_pixmap = QPixmap(icon_path)
                if not icon_pixmap.isNull():
                    # Create icons for different resolutions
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
        """Center the main window on screen"""
        screen_geometry = self.screen().availableGeometry()
        window_geometry = self.frameGeometry()

        center_x = screen_geometry.center().x() - (window_geometry.width() // 2)
        center_y = screen_geometry.center().y() - (window_geometry.height() // 2)

        self.move(center_x, center_y)
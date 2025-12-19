"""
Main System View for CartiMart POS System
Contains all main interface components including:
- Dashboard Page
- POS (Point of Sale) Page
- Inventory Management Page
- Reports Page
- Various dialog windows and custom widgets
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QFrame, QGridLayout, QScrollArea, QStackedWidget, QAbstractItemView,
    QDialog, QFormLayout, QDateEdit, QMessageBox, QComboBox, QSpinBox, QDoubleSpinBox,
    QProgressBar, QGroupBox, QFileDialog, QApplication, QProgressDialog
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QDate, QRect
from PyQt6.QtGui import QFont, QPixmap, QColor, QCursor, QPainter, QPen, QBrush, QFontMetrics, QIcon
import os

# ==========================================
# APPLICATION STYLE CONSTANTS
# ==========================================

# Primary color scheme
BASE_COLOR = "#4D93F4"
COMPLEMENTARY_COLORS = {
    "primary": "#4D93F4",  # Main blue color
    "secondary": "#FFF455",  # Accent yellow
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
    Dialog for selecting report parameters before PDF generation.
    Supports daily, monthly, and yearly reports.
    """

    def __init__(self, parent=None):
        """Initialize export report dialog"""
        super().__init__(parent)
        self.setWindowTitle("Generate Report")
        self.setFixedSize(400, 320)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
            QComboBox {{
                color: black;
            }}
            QComboBox QAbstractItemView {{
                color: black;
                background-color: white;
                selection-background-color: {COMPLEMENTARY_COLORS['primary']};
                selection-color: white;
            }}
            QSpinBox {{
                color: black;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Dialog title
        title = QLabel("📊 Generate PDF Report")
        title.setFont(QFont(FONT_FAMILY, 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #111827; padding-bottom: 10px;")
        layout.addWidget(title)

        # Report type selection
        type_layout = QHBoxLayout()
        type_label = QLabel("Report Type:")
        type_label.setStyleSheet("color: #4B5563; font-weight: bold;")
        type_layout.addWidget(type_label)

        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems(["Daily Report", "Monthly Report", "Yearly Report"])
        self.report_type_combo.setStyleSheet(f"""
            QComboBox {{
                padding: 8px;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                background-color: white;
                color: black;
                font-family: {FONT_FAMILY};
            }}
        """)
        self.report_type_combo.currentTextChanged.connect(self.update_ui)
        type_layout.addWidget(self.report_type_combo)
        type_layout.addStretch()
        layout.addLayout(type_layout)

        # Date selection frame (for daily reports)
        self.date_frame = QFrame()
        date_frame_layout = QVBoxLayout(self.date_frame)
        date_layout = QHBoxLayout()
        date_label = QLabel("Select Date:")
        date_label.setStyleSheet("color: #4B5563; font-weight: bold;")
        date_layout.addWidget(date_label)

        self.date_selector = QDateEdit()
        self.date_selector.setDate(QDate.currentDate())
        self.date_selector.setCalendarPopup(True)
        self.date_selector.setDisplayFormat("MMMM dd, yyyy")
        self.date_selector.setStyleSheet(f"""
            QDateEdit {{
                padding: 8px;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                background-color: white;
                color: black;
                font-family: {FONT_FAMILY};
            }}
        """)
        date_layout.addWidget(self.date_selector)
        date_layout.addStretch()
        date_frame_layout.addLayout(date_layout)
        layout.addWidget(self.date_frame)

        # Month selection frame (for monthly reports)
        self.month_frame = QFrame()
        self.month_frame.setVisible(False)
        month_frame_layout = QVBoxLayout(self.month_frame)
        month_layout = QHBoxLayout()
        month_label = QLabel("Select Month:")
        month_label.setStyleSheet("color: #4B5563; font-weight: bold;")
        month_layout.addWidget(month_label)

        self.month_combo = QComboBox()
        self.month_combo.addItems([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        self.month_combo.setCurrentIndex(QDate.currentDate().month() - 1)
        self.month_combo.setStyleSheet(f"""
            QComboBox {{
                padding: 8px;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                background-color: white;
                color: black;
                font-family: {FONT_FAMILY};
            }}
        """)
        month_layout.addWidget(self.month_combo)
        month_layout.addStretch()
        month_frame_layout.addLayout(month_layout)
        layout.addWidget(self.month_frame)

        # Year selection frame
        self.year_frame = QFrame()
        year_frame_layout = QVBoxLayout(self.year_frame)
        year_layout = QHBoxLayout()
        self.year_label = QLabel("Select Year:")
        self.year_label.setStyleSheet("color: #4B5563; font-weight: bold;")
        year_layout.addWidget(self.year_label)

        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, QDate.currentDate().year())
        self.year_spin.setValue(QDate.currentDate().year())
        self.year_spin.setStyleSheet(f"""
            QSpinBox {{
                padding: 8px;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                background-color: white;
                color: black;
                font-family: {FONT_FAMILY};
            }}
        """)
        year_layout.addWidget(self.year_spin)
        year_layout.addStretch()
        year_frame_layout.addLayout(year_layout)
        layout.addWidget(self.year_frame)
        self.year_frame.setVisible(False)

        # Information label
        self.info_label = QLabel("Select a date for the daily report")
        self.info_label.setStyleSheet("""
            color: #6B7280; 
            font-size: 11px; 
            font-style: italic;
            padding: 8px;
            background-color: #F3F4F6;
            border-radius: 4px;
        """)
        layout.addWidget(self.info_label)

        layout.addStretch()

        # Action buttons
        button_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setFixedHeight(40)
        self.btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: #F3F4F6;
                color: #374151;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{
                background-color: #E5E7EB;
            }}
        """)
        self.btn_cancel.clicked.connect(self.reject)
        button_layout.addWidget(self.btn_cancel)

        self.btn_generate = QPushButton("Generate PDF")
        self.btn_generate.setFixedHeight(40)
        self.btn_generate.setStyleSheet(f"""
            QPushButton {{
                background-color: {COMPLEMENTARY_COLORS['primary']};
                color: black;
                font-weight: bold;
                border-radius: 6px;
                font-family: {FONT_FAMILY};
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
        """
        Update UI based on selected report type

        Args:
            report_type: Selected report type (Daily, Monthly, Yearly)
        """
        if report_type == "Daily Report":
            self.date_frame.setVisible(True)
            self.month_frame.setVisible(False)
            self.year_frame.setVisible(False)
            self.year_label.setText("Select Year:")
            self.info_label.setText("📅 Select a specific date for the daily report")
        elif report_type == "Monthly Report":
            self.date_frame.setVisible(False)
            self.month_frame.setVisible(True)
            self.year_frame.setVisible(True)
            self.year_label.setText("Year:")
            self.info_label.setText("📊 Select month and year for the monthly report")
        elif report_type == "Yearly Report":
            self.date_frame.setVisible(False)
            self.month_frame.setVisible(False)
            self.year_frame.setVisible(True)
            self.year_label.setText("Select Year:")
            self.info_label.setText("📈 Select a year for the yearly report")

    def get_report_type(self):
        """Get selected report type"""
        return self.report_type_combo.currentText()

    def get_date(self):
        """Get selected date for daily reports"""
        return self.date_selector.date().toPyDate()

    def get_month(self):
        """Get selected month for monthly reports"""
        return self.month_combo.currentIndex() + 1

    def get_year(self):
        """Get selected year for reports"""
        return self.year_spin.value()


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

    def update_data(self, value, subtitle, subtitle_color=None):
        """
        Update card data

        Args:
            value: New main value
            subtitle: New subtitle text
            subtitle_color: New subtitle color
        """
        self.lbl_value.setText(value)
        self.lbl_sub.setText(subtitle)
        if subtitle_color:
            self.lbl_sub.setStyleSheet(f"""
                color: {subtitle_color}; 
                font-size: 11px; 
                font-weight: bold; 
                background-color: transparent; 
            """)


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


class TransactionHistoryDialog(QDialog):
    """
    Dialog for displaying today's transaction history.
    Used by cashiers to review daily sales.
    """

    def __init__(self, parent=None):
        """Initialize transaction history dialog"""
        super().__init__(parent)
        self.setWindowTitle("Today's Transaction History")
        self.setFixedSize(600, 500)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: white;
                font-family: {FONT_FAMILY};
            }}
        """)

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

        # Close button
        btn_close = QPushButton("Close")
        btn_close.setFixedHeight(40)
        btn_close.setStyleSheet(f"""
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
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)

    def update_data(self, transactions, total_amount):
        """
        Update dialog with transaction data

        Args:
            transactions: List of transaction dictionaries
            total_amount: Total sales amount
        """
        from datetime import datetime

        # Update date
        self.lbl_date.setText(f"Date: {datetime.now().strftime('%B %d, %Y')}")

        # Update summary
        self.lbl_summary.setText(f"Total Transactions: {len(transactions)}")

        # Update total sales
        self.lbl_total.setText(f"Total Sales Today: ₱ {total_amount:,.2f}")

        # Update table
        self.table.setRowCount(len(transactions))
        for i, transaction in enumerate(transactions):
            self.table.setItem(i, 0, QTableWidgetItem(transaction['time']))
            self.table.setItem(i, 1, QTableWidgetItem(transaction['transaction_id']))
            self.table.setItem(i, 2, QTableWidgetItem(transaction['items']))
            self.table.setItem(i, 3, QTableWidgetItem(transaction['amount']))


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

        # Category filter buttons
        btn_style = f"""
            QPushButton {{ 
                background-color: {COMPLEMENTARY_COLORS['primary']}; 
                color: "141313"; 
                border-radius: 8px; 
                padding: 8px 15px; 
                font-weight: bold; 
                border: none;
                font-family: {FONT_FAMILY};
            }}
            QPushButton:hover {{ 
                border: 2px solid {COMPLEMENTARY_COLORS['primary']};
                background-color: #2C38A1; 
                color: #141313;
            }}
        """
        self.btn_food = QPushButton("Food")
        self.btn_food.setStyleSheet(btn_style)
        self.btn_essentials = QPushButton("Essentials")
        self.btn_essentials.setStyleSheet(btn_style)
        self.btn_beverages = QPushButton("Beverages")
        self.btn_beverages.setStyleSheet(btn_style)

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

    def add_product_button(self, name, price, stock, row, col, icon_pixmap=None):
        """
        Add product card to grid

        Args:
            name: Product name
            price: Product price
            stock: Product stock
            row: Grid row
            col: Grid column
            icon_pixmap: Product image

        Returns:
            Created product card
        """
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
                dialog.get_year()
            )

    def export_pdf_report(self, report_type, date, month, year):
        """
        Generate and export PDF report

        Args:
            report_type: Type of report (Daily, Monthly, Yearly)
            date: Date for daily report
            month: Month for monthly report
            year: Year for report
        """
        try:
            # Get controller reference
            controller = self.get_controller()
            if not controller:
                QMessageBox.warning(self, "Error", "Cannot access system controller.")
                return

            # Show progress dialog
            progress_dialog = QProgressDialog("Generating PDF Report...", "Cancel", 0, 100, self)
            progress_dialog.setWindowTitle("Report Generation")
            progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            progress_dialog.setMinimumDuration(0)
            progress_dialog.setValue(10)
            QApplication.processEvents()

            progress_dialog.setValue(30)
            QApplication.processEvents()

            try:
                # Generate appropriate report
                if report_type == "Daily Report":
                    pdf = controller.model.generate_daily_report_pdf(date)
                    title = f"Daily_Report_{date.strftime('%Y-%m-%d')}"
                elif report_type == "Monthly Report":
                    pdf = controller.model.generate_monthly_report_pdf(year, month)
                    title = f"Monthly_Report_{year}_{month:02d}"
                elif report_type == "Yearly Report":
                    pdf = controller.model.generate_yearly_report_pdf(year)
                    title = f"Yearly_Report_{year}"
                else:
                    QMessageBox.warning(self, "Error", "Invalid report type selected.")
                    return
            except AttributeError as e:
                QMessageBox.critical(
                    self,
                    "Missing Method",
                    f"PDF generation method not found in model."
                )
                return
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Generation Error",
                    f"Failed to generate PDF."
                )
                return

            progress_dialog.setValue(70)
            QApplication.processEvents()

            # Get save location
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save PDF Report",
                f"CartiMart_{title}.pdf",
                "PDF Files (*.pdf);;All Files (*)"
            )

            if not file_path:
                progress_dialog.close()
                return

            if not file_path.lower().endswith('.pdf'):
                file_path += '.pdf'

            try:
                # Save PDF file
                pdf.output(file_path)
                progress_dialog.setValue(100)
                QApplication.processEvents()

                # Show success message
                success_msg = QMessageBox()
                success_msg.setWindowTitle("✅ Report Generated")
                success_msg.setText(f"PDF report generated successfully!")
                success_msg.setInformativeText(
                    f"📄 File: {os.path.basename(file_path)}\n"
                    f"📁 Location: {os.path.dirname(file_path)}\n"
                    f"📊 Type: {report_type}"
                )
                success_msg.setStandardButtons(QMessageBox.StandardButton.Ok)
                success_msg.setDefaultButton(QMessageBox.StandardButton.Ok)
                success_msg.exec()

                # Open PDF file
                self.open_pdf_file(file_path)

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "❌ Save Error",
                    f"Failed to save PDF file."
                )

            progress_dialog.close()

        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Export Error",
                f"Failed to generate PDF report."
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

    def update_financial_summary(self, monthly_sales, additional_data=None):
        """
        Update financial summary display

        Args:
            monthly_sales: Monthly sales amount
            additional_data: Additional analytics data
        """
        if additional_data is None:
            additional_data = {}

        projected = additional_data.get('projected_sales', 0.0)
        avg_basket = additional_data.get('avg_basket', 0.0)
        top_cat = additional_data.get('top_category', "N/A")
        daily_sales = additional_data.get('daily_sales', 0.0)
        yearly_sales = additional_data.get('yearly_sales', 0.0)
        category_data = additional_data.get('category_data', {})

        # Update KPI cards
        if "Monthly Revenue" in self.kpi_labels:
            self.kpi_labels["Monthly Revenue"].setText(f"₱ {monthly_sales:,.2f}")
        if "Projected Sales" in self.kpi_labels:
            self.kpi_labels["Projected Sales"].setText(f"₱ {projected:,.2f}")
        if "Avg. Basket" in self.kpi_labels:
            self.kpi_labels["Avg. Basket"].setText(f"₱ {avg_basket:,.2f}")
        if "Top Category" in self.kpi_labels:
            self.kpi_labels["Top Category"].setText(str(top_cat))

        # Update goal progress
        daily_target = 2000
        daily_pct = int((daily_sales / daily_target) * 100) if daily_target > 0 else 0
        self.lbl_daily_pct.setText(f"{min(100, daily_pct)}%")
        self.daily_prog.setValue(min(100, daily_pct))
        self.lbl_daily_value.setText(f"₱ {daily_sales:,.2f}")

        monthly_target = 50000
        monthly_pct = int((monthly_sales / monthly_target) * 100) if monthly_target > 0 else 0
        self.lbl_monthly_pct.setText(f"{min(100, monthly_pct)}%")
        self.monthly_prog.setValue(min(100, monthly_pct))
        self.lbl_monthly_value.setText(f"₱ {monthly_sales:,.2f}")

        yearly_target = 600000
        yearly_pct = int((yearly_sales / yearly_target) * 100) if yearly_target > 0 else 0
        self.lbl_yearly_pct.setText(f"{min(100, yearly_pct)}%")
        self.yearly_prog.setValue(min(100, yearly_pct))
        self.lbl_yearly_value.setText(f"₱ {yearly_sales:,.2f}")

        # Update progress bar colors
        daily_color = self.get_progress_color(daily_pct)
        self.update_progress_bar_style(self.daily_prog, daily_color)

        monthly_color = self.get_progress_color(monthly_pct)
        self.update_progress_bar_style(self.monthly_prog, monthly_color)

        yearly_color = self.get_progress_color(yearly_pct)
        self.update_progress_bar_style(self.yearly_prog, yearly_color)

        # Update goal status message
        self.update_goal_status_message(daily_pct, monthly_pct, yearly_pct)

        # Update category performance
        if category_data:
            self.update_category_performance(category_data)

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
        Update bar graph with product data

        Args:
            top_items: List of top selling products
        """
        clean_data = []

        if top_items:
            for item in top_items[:5]:
                try:
                    if len(item) == 3:
                        name, qty, price = item
                        clean_data.append((str(name), int(qty), float(price)))
                    else:
                        continue
                except Exception as e:
                    continue

        # Update chart and table
        chart_data = [(name, qty) for name, qty, price in clean_data]
        self.bar_chart.set_data(chart_data)
        self.update_table_data(clean_data)

    def update_table_data(self, data):
        """
        Update performance table

        Args:
            data: Product performance data
        """
        self.table.setRowCount(len(data))

        for i, item in enumerate(data):
            try:
                if len(item) == 3:
                    name, qty, price = item
                elif len(item) == 2:
                    name, qty = item
                    price = 0.0
                else:
                    continue

                self.table.setItem(i, 0, QTableWidgetItem(str(name)))
                status = QTableWidgetItem("In Stock")
                status.setForeground(QColor(COMPLEMENTARY_COLORS['dark']))
                self.table.setItem(i, 1, status)
                self.table.setItem(i, 2, QTableWidgetItem(f"₱ {price:.2f}"))
                self.table.setItem(i, 3, QTableWidgetItem(str(qty)))
            except Exception:
                continue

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
                background-color: #87A9FF;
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
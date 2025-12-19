from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QFrame, QGridLayout, QScrollArea, QStackedWidget, QAbstractItemView,
    QDialog, QFormLayout, QDateEdit, QMessageBox, QComboBox, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal, QDate
from PyQt6.QtGui import QFont, QPixmap, QColor, QCursor


# ==========================================
# HELPER: POP-UP DIALOG (CRASH FIXED!)
# ==========================================
class ItemDetailsDialog(QDialog):
    def __init__(self, parent=None, item_data=None):
        super().__init__(parent)
        self.setWindowTitle("Item Details")
        self.setFixedSize(400, 350)
        self.setStyleSheet("background-color: white; color: black;")

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        # --- Initialize ALL widgets FIRST ---
        self.inp_name = QLineEdit()

        self.inp_category = QComboBox()
        self.inp_category.addItems(["Food", "Beverages", "Essentials", "Other"])

        self.inp_price = QDoubleSpinBox()
        self.inp_price.setMaximum(100000)
        self.inp_price.setPrefix("₱ ")

        self.inp_stock = QSpinBox()
        self.inp_stock.setMaximum(10000)

        # CRITICAL: Initialize expiry BEFORE type combo
        self.inp_expiry = QDateEdit()
        self.inp_expiry.setDate(QDate.currentDate())
        self.inp_expiry.setCalendarPopup(True)
        self.inp_expiry.setEnabled(False)  # Disabled by default

        # CRITICAL: Initialize type combo AFTER expiry
        self.inp_type = QComboBox()
        self.inp_type.addItems(["Non-Perishable", "Perishable"])

        # CRITICAL: Connect signal LAST after both widgets exist
        self.inp_type.currentIndexChanged.connect(self.toggle_expiry)

        # Pre-fill data if editing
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

        # Add to form
        form_layout.addRow("Item Name:", self.inp_name)
        form_layout.addRow("Category:", self.inp_category)
        form_layout.addRow("Price:", self.inp_price)
        form_layout.addRow("Stock Qty:", self.inp_stock)
        form_layout.addRow("Type:", self.inp_type)
        form_layout.addRow("Expiry Date:", self.inp_expiry)

        layout.addLayout(form_layout)

        # --- Buttons ---
        btn_box = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_cancel = QPushButton("Cancel")

        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        for btn in [self.btn_save, self.btn_cancel]:
            btn.setFixedHeight(35)

        self.btn_save.setStyleSheet("background-color: #1E3A8A; color: white; font-weight: bold; border-radius: 5px;")
        self.btn_cancel.setStyleSheet("background-color: #7F8C8D; color: white; font-weight: bold; border-radius: 5px;")

        btn_box.addWidget(self.btn_cancel)
        btn_box.addWidget(self.btn_save)
        layout.addLayout(btn_box)
        self.setLayout(layout)

    def toggle_expiry(self):
        """Enable/disable expiry date based on selection"""
        is_perishable = self.inp_type.currentText() == "Perishable"
        self.inp_expiry.setEnabled(is_perishable)

    def get_data(self):
        """Return form data as dictionary"""
        return {
            "name": self.inp_name.text(),
            "category": self.inp_category.currentText(),
            "price": self.inp_price.value(),
            "stock": self.inp_stock.value(),
            "is_perishable": self.inp_type.currentText() == "Perishable",
            "expiry": self.inp_expiry.date().toString(
                "yyyy-MM-dd") if self.inp_type.currentText() == "Perishable" else None
        }


# ==========================================
# CUSTOM WIDGET: DASHBOARD CARD
# ==========================================
class DashboardCard(QFrame):
    clicked = pyqtSignal()

    def __init__(self, title, value, color, subtitle="", subtitle_color="gray"):
        super().__init__()
        self.setStyleSheet(f"""
            DashboardCard {{
                background-color: {color}; 
                border-radius: 15px;
            }}
            DashboardCard:hover {{
                border: 2px solid #333;
            }}
        """)
        self.setFixedSize(180, 180)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 20, 15, 20)
        self.setLayout(layout)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: black; font-size: 14px; font-weight: bold; background-color: transparent;")
        layout.addWidget(lbl_title)

        layout.addStretch()

        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet("color: black; font-size: 28px; font-weight: bold; background-color: transparent;")
        self.lbl_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_value)

        self.lbl_sub = QLabel(subtitle)
        self.lbl_sub.setStyleSheet(
            f"color: {subtitle_color}; font-size: 11px; font-weight: bold; background-color: transparent; margin-top: 5px;")
        self.lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_sub)

        layout.addStretch()

    def mousePressEvent(self, event):
        self.clicked.emit()

    def update_data(self, value, subtitle, subtitle_color="black"):
        self.lbl_value.setText(value)
        self.lbl_sub.setText(subtitle)
        self.lbl_sub.setStyleSheet(
            f"color: {subtitle_color}; font-size: 11px; font-weight: bold; background-color: transparent; margin-top: 5px;"
        )


# ==========================================
# CUSTOM WIDGET: POS PRODUCT CARD
# ==========================================
class ProductCard(QFrame):
    clicked = pyqtSignal()

    def __init__(self, name, price, stock, icon_pixmap=None):
        super().__init__()
        self.setFixedSize(185, 200)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        border_color = "#e0e0e0"
        bg_color = "white"
        if stock <= 0:
            bg_color = "#f2f2f2"

        self.setStyleSheet(f"""
            ProductCard {{
                background-color: {bg_color};
                border-radius: 15px;
                border: 1px solid {border_color};
            }}
            ProductCard:hover {{
                border: 2px solid #5FA8D3;
                background-color: #f0f8ff;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)
        self.setLayout(layout)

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

        lbl_name = QLabel(name)
        lbl_name.setStyleSheet(
            "font-weight: bold; font-size: 13px; color: #333; background-color: transparent; border: none;")
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignLeft)
        font_metrics = lbl_name.fontMetrics()
        elided_text = font_metrics.elidedText(name, Qt.TextElideMode.ElideRight, 150)
        lbl_name.setText(elided_text)
        layout.addWidget(lbl_name)

        lbl_price = QLabel(f"₱ {price:.2f}")
        lbl_price.setStyleSheet(
            "color: #1E3A8A; font-size: 15px; font-weight: bold; background-color: transparent; border: none;")
        lbl_price.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(lbl_price)

        stock_text = f"Stock: {stock}" if stock > 0 else "OUT OF STOCK"
        stock_color = "gray" if stock > 10 else "#D32F2F"
        lbl_stock = QLabel(stock_text)
        lbl_stock.setStyleSheet(f"color: {stock_color}; font-size: 12px; background-color: transparent; border: none;")
        lbl_stock.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(lbl_stock)

        layout.addStretch()

    def mousePressEvent(self, event):
        self.clicked.emit()


# ==========================================
# PAGE 1: DASHBOARD (UPDATED WITH CLICKABLE CARDS)
# ==========================================
class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)

        title = QLabel("Dashboard Overview")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(title)

        subtitle = QLabel("Live System Status")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet("color: gray; margin-bottom: 10px; background-color: transparent;")
        layout.addWidget(subtitle)

        layout.addSpacing(30)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(40)
        cards_layout.addSpacing(30)

        # Total Sales Card - Now clickable
        self.card_sales = DashboardCard("Total Sales", "₱ 0.00", "#5FA8D3", "Today's Sales", "gray")
        cards_layout.addWidget(self.card_sales)

        # Low Stock Card - Now clickable
        self.card_stock = DashboardCard("Low Stock", "0", "#1E3A8A", "Items Need Restocking", "red")
        cards_layout.addWidget(self.card_stock)

        # Changed from "Transact" to "Inventory Value"
        self.card_inventory_value = DashboardCard("Inventory Value", "₱ 0.00", "#FFF455", "Total Stock Value", "black")
        cards_layout.addWidget(self.card_inventory_value)

        cards_layout.addStretch()
        layout.addLayout(cards_layout)

        layout.addSpacing(60)

        lbl_activity = QLabel("Recent Transactions")
        lbl_activity.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        lbl_activity.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(lbl_activity)

        self.dash_table = QTableWidget(0, 4)
        self.dash_table.setFixedHeight(250)
        self.dash_table.setHorizontalHeaderLabels(["Time", "Transaction ID", "Items", "Amount"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dash_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dash_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dash_table.setStyleSheet("""
            QTableWidget { background-color: transparent; color: black; gridline-color: #ccc; border: 1px solid #ccc; } 
            QHeaderView::section { color: black; background-color: #E2E8F0; font-weight: bold; border: none; padding: 5px; }
            QTableWidget::item { padding-left: 10px; border-bottom: 1px solid #eee; }
            QTableWidget::item:selected { background-color: #3498DB; color: white; }
        """)
        self.dash_table.verticalHeader().setVisible(False)
        layout.addWidget(self.dash_table)
        layout.addStretch()


# ==========================================
# PAGE 2: POS (UPDATED FOR DATABASE INTEGRATION)
# ==========================================
class PosPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # ================= LEFT SIDE =================
        left_container = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_container.setLayout(left_layout)

        header_row = QHBoxLayout()
        title_pos = QLabel("Point of Sale (POS)")
        title_pos.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title_pos.setStyleSheet("color: black; background-color: transparent;")
        left_layout.addWidget(title_pos)
        left_layout.addSpacing(15)

        # Search
        search_filter_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search items...")
        self.search_input.setFixedHeight(40)
        self.search_input.setStyleSheet(
            "padding: 8px; border-radius: 10px; border: 1px solid #ccc; color: black; background-color: white;")
        search_filter_row.addWidget(self.search_input, 60)

        search_filter_row.addSpacing(20)

        # Category Buttons
        btn_style = """
            QPushButton { background-color: #D6C296; color: black; border-radius: 8px; padding: 8px 15px; font-weight: bold; border: none; }
            QPushButton:hover { background-color: #C4B085; }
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

        # --- ITEM COUNT INDICATOR (Below Search) ---
        self.lbl_item_count = QLabel("Showing 0 items")
        self.lbl_item_count.setStyleSheet("color: #7F8C8D; font-size: 12px; margin-left: 5px; font-style: italic;")
        left_layout.addWidget(self.lbl_item_count)
        left_layout.addSpacing(10)

        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)  # Disable Horizontal Scroll
        scroll.setStyleSheet("""
            QScrollArea { border: none; background-color: transparent; }
            QScrollBar:vertical { border: none; background: #F0F0F0; width: 14px; border-radius: 7px; }
            QScrollBar::handle:vertical { background: #1E3A8A; min-height: 30px; border-radius: 7px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)

        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background-color: transparent;")

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(5, 5, 5, 5)  # Margins to prevent card cut-off
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.grid_widget.setLayout(self.grid_layout)
        scroll.setWidget(self.grid_widget)
        left_layout.addWidget(scroll)

        # ================= RIGHT SIDE =================
        right_container = QFrame()
        right_container.setFixedWidth(380)
        right_container.setStyleSheet("background-color: #F8FAFF; border-left: 1px solid #ddd;")
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(20, 30, 20, 30)
        right_container.setLayout(right_layout)

        self.lbl_cart = QLabel("Cart(0)")
        self.lbl_cart.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.lbl_cart.setStyleSheet("color: black; background-color: transparent;")
        right_layout.addWidget(self.lbl_cart)

        right_layout.addSpacing(10)

        # Cart Table - UPDATED: 5 columns instead of 4
        self.cart_table = QTableWidget(0, 5)  # Changed from 4 to 5 columns
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Total", "Unit Price", "Product ID"])  # Added Product ID
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.cart_table.setColumnHidden(3, True)  # Hide unit price column
        self.cart_table.setColumnHidden(4, True)  # NEW: Hide product ID column

        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setShowGrid(False)
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)  # Select whole row
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)  # No Editing
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # No Dotted Line
        self.cart_table.setStyleSheet("""
            QTableWidget { border: none; background-color: transparent; color: black; font-size: 13px; outline: 0; }
            QHeaderView::section { background-color: transparent; color: gray; font-weight: bold; border: none; }
            QTableWidget::item { border-bottom: 1px solid #eee; padding: 5px; }
            QTableWidget::item:selected { background-color: #3498DB; color: white; }
        """)
        right_layout.addWidget(self.cart_table)

        qty_layout = QHBoxLayout()
        qty_layout.addStretch()
        self.btn_minus = QPushButton("-")
        self.btn_plus = QPushButton("+")
        for b in [self.btn_minus, self.btn_plus]:
            b.setFixedSize(40, 40)
            b.setStyleSheet("""
                QPushButton { background-color: #E2E8F0; border-radius: 20px; font-weight: bold; font-size: 18px; color: black; }
                QPushButton:hover { background-color: #CBD5E0; }
            """)
        qty_layout.addWidget(self.btn_minus)
        qty_layout.addSpacing(20)
        qty_layout.addWidget(self.btn_plus)
        right_layout.addLayout(qty_layout)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: #ccc;")
        right_layout.addWidget(line)
        right_layout.addSpacing(10)

        calc_layout = QGridLayout()
        calc_layout.setSpacing(10)
        self.lbl_grand_total = QLabel("Total Sale: ₱ 0.00")
        self.lbl_grand_total.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        self.lbl_grand_total.setStyleSheet("color: black; margin-bottom: 10px;")
        calc_layout.addWidget(self.lbl_grand_total, 0, 0, 1, 2)

        def add_calc_row(row_idx, label_text, value_widget=None):
            lbl = QLabel(label_text)
            lbl.setStyleSheet("color: #404040; font-weight: bold;")
            calc_layout.addWidget(lbl, row_idx, 0)
            if value_widget:
                calc_layout.addWidget(value_widget, row_idx, 1)
            else:
                val = QLabel("₱ 0.00")
                val.setAlignment(Qt.AlignmentFlag.AlignRight)
                val.setStyleSheet("color: black;")
                calc_layout.addWidget(val, row_idx, 1)
                return val

        self.lbl_subtotal = add_calc_row(1, "Subtotal:")
        self.input_cash = QLineEdit()
        self.input_cash.setPlaceholderText("Amount Received")
        self.input_cash.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.input_cash.setStyleSheet(
            "padding: 5px; border: 1px solid #ccc; border-radius: 5px; color: black; background-color: white;")
        add_calc_row(2, "Cash Received:", self.input_cash)
        self.lbl_change = add_calc_row(3, "Change:")
        right_layout.addLayout(calc_layout)
        right_layout.addSpacing(20)

        # --- BUTTONS: CLEAR & CHECKOUT (BLUE & YELLOW) ---
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_clear = QPushButton("Clear Cart")
        self.btn_clear.setFixedHeight(50)
        self.btn_clear.setStyleSheet(
            "background-color: #4299E1; color: black; font-weight: bold; border-radius: 10px; font-size: 16px;")

        self.btn_checkout = QPushButton("Checkout")
        self.btn_checkout.setObjectName("Checkout")
        self.btn_checkout.setFixedHeight(50)
        self.btn_checkout.setStyleSheet(
            "background-color: #FFF455; color: black; font-weight: bold; border-radius: 10px; font-size: 16px;")

        btn_row.addWidget(self.btn_clear, 1)
        btn_row.addWidget(self.btn_checkout, 1)
        right_layout.addLayout(btn_row)

        layout.addWidget(left_container, 70)
        layout.addWidget(right_container, 30)

    def add_product_button(self, name, price, stock, row, col, icon_pixmap=None):
        card = ProductCard(name, price, stock, icon_pixmap)
        self.grid_layout.addWidget(card, row, col)
        return card

    def clear_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    # NEW: Updates the item count label
    def update_item_count(self, count):
        self.lbl_item_count.setText(f"Showing {count} items")

    # NEW: Updates cart header
    def update_cart_header(self, count):
        self.lbl_cart.setText(f"Cart({count})")


# ==========================================
# PAGE 3: INVENTORY (UPDATED WITH REFRESH BUTTON)
# ==========================================
class InventoryPage(QWidget):
    item_add_requested = pyqtSignal(dict)
    item_edit_requested = pyqtSignal(int, dict)
    item_delete_requested = pyqtSignal(int)
    refresh_requested = pyqtSignal()  # NEW: Signal for refresh

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        self.setLayout(layout)

        header = QLabel("Inventory Management")
        header.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        header.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(header)
        layout.addSpacing(10)

        table_container = QFrame()
        table_container.setStyleSheet("background-color: #F0F4FF; border-radius: 15px;")
        tc_layout = QVBoxLayout()
        table_container.setLayout(tc_layout)

        self.inv_table = QTableWidget(0, 7)
        self.inv_table.setHorizontalHeaderLabels(
            ["#", "ID", "Item Name", "Category", "Price", "Stock", "Expiry/Status"])
        self.inv_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.inv_table.setColumnWidth(0, 50)
        self.inv_table.setColumnHidden(1, True)

        self.inv_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.inv_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.inv_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # No Dotted Focus Line

        self.inv_table.setStyleSheet("""
            QTableWidget { background-color: transparent; border: none; color: black; outline: 0; } 
            QHeaderView::section { background-color: transparent; color: black; font-weight: bold; border-bottom: 2px solid #ccc;}
            QTableWidget::item { padding: 5px; }
            QTableWidget::item:selected { background-color: #3498DB; color: white; }
        """)
        self.inv_table.verticalHeader().setVisible(False)
        tc_layout.addWidget(self.inv_table)

        layout.addWidget(table_container)
        layout.addSpacing(20)

        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        btn_layout.setSpacing(15)

        def create_action_btn(text, color, slot):
            btn = QPushButton(text)
            btn.setFixedSize(150, 50)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(
                f"QPushButton {{ background-color: {color}; border-radius: 10px; color: black; font-weight: bold; font-size: 16px; }}")
            btn.clicked.connect(slot)
            return btn

        self.btn_add = create_action_btn("Add Item", "#88A4F6", self.handle_add)
        self.btn_edit = create_action_btn("Edit Item", "#88A4F6", self.handle_edit)
        self.btn_delete = create_action_btn("Delete Item", "#FFF455", self.handle_delete)
        self.btn_refresh = create_action_btn("Refresh", "#5FA8D3", self.handle_refresh)  # NEW: Refresh button

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_refresh)  # NEW: Add refresh button
        layout.addLayout(btn_layout)

    def add_row(self, db_id, name, category, price, stock, expiry_date):
        row = self.inv_table.rowCount()
        self.inv_table.insertRow(row)
        self.inv_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.inv_table.setItem(row, 1, QTableWidgetItem(str(db_id)))
        self.inv_table.setItem(row, 2, QTableWidgetItem(str(name)))
        self.inv_table.setItem(row, 3, QTableWidgetItem(str(category)))
        self.inv_table.setItem(row, 4, QTableWidgetItem(f"₱ {price:.2f}"))

        stock_item = QTableWidgetItem(str(stock))
        if stock < 5:
            stock_item.setForeground(QColor("red"))
            stock_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.inv_table.setItem(row, 5, stock_item)

        if expiry_date:
            exp_item = QTableWidgetItem(str(expiry_date))
        else:
            exp_item = QTableWidgetItem("Non-Perishable")
            exp_item.setForeground(QColor("green"))
        self.inv_table.setItem(row, 6, exp_item)

    def clear_table(self):
        self.inv_table.setRowCount(0)

    def handle_add(self):
        dialog = ItemDetailsDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            self.item_add_requested.emit(data)

    def handle_edit(self):
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to edit.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())

        expiry_text = self.inv_table.item(row_idx, 6).text()
        is_perishable = expiry_text != "Non-Perishable"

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
        selected_rows = self.inv_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select an item to delete.")
            return
        row_idx = selected_rows[0].row()
        item_id = int(self.inv_table.item(row_idx, 1).text())
        item_name = self.inv_table.item(row_idx, 2).text()
        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete '{item_name}'?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            self.item_delete_requested.emit(item_id)

    def handle_refresh(self):
        """Emit refresh signal"""
        self.refresh_requested.emit()


# ==========================================
# PAGE 4: REPORTS (UPDATED & TEXT COLOR FIXED)
# ==========================================
class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)

        header = QLabel("Sales Reports")
        header.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        header.setStyleSheet("color: black; background-color: transparent;")
        layout.addWidget(header)
        layout.addSpacing(20)

        content_layout = QHBoxLayout()

        # ================= GRAPH =================
        graph_container = QFrame()
        graph_container.setStyleSheet(
            "background-color: #F0F4FF; border-radius: 15px; color: black;"
        )
        graph_layout = QVBoxLayout(graph_container)

        lbl_graph_title = QLabel("Top Selling Items")
        lbl_graph_title.setStyleSheet(
            "color: black; font-weight: bold; font-size: 16px;"
        )
        graph_layout.addWidget(lbl_graph_title)

        self.bars_area = QHBoxLayout()
        self.bars_area.setAlignment(Qt.AlignmentFlag.AlignBottom)
        graph_layout.addLayout(self.bars_area)

        content_layout.addWidget(graph_container, 60)

        # ================= SUMMARY =================
        summary_container = QFrame()
        summary_container.setStyleSheet(
            "background-color: #F0F4FF; border-radius: 15px; color: black;"
        )
        summary_layout = QVBoxLayout(summary_container)

        lbl_summary_title = QLabel("Financial Summary")
        lbl_summary_title.setStyleSheet(
            "color: black; font-weight: bold; font-size: 18px;"
        )
        summary_layout.addWidget(lbl_summary_title)

        self.lbl_target = QLabel("₱ 50,000.00")
        self.lbl_current = QLabel("₱ 0.00")
        self.lbl_progress = QLabel("0%")
        self.lbl_projected = QLabel("₱ 0.00")

        for lbl in [
            self.lbl_target,
            self.lbl_current,
            self.lbl_progress,
            self.lbl_projected
        ]:
            lbl.setStyleSheet("color: black;")

        summary_layout.addLayout(self._summary_row("Target Monthly", self.lbl_target))
        summary_layout.addLayout(self._summary_row("Current Sales", self.lbl_current))
        summary_layout.addLayout(self._summary_row("Progress", self.lbl_progress))
        summary_layout.addLayout(self._summary_row("Projected", self.lbl_projected))
        summary_layout.addStretch()

        content_layout.addWidget(summary_container, 40)
        layout.addLayout(content_layout)

    # ---------- BAR GRAPH ----------
    def update_bar_graph(self, top_items):
        # Clear old bars
        while self.bars_area.count():
            item = self.bars_area.takeAt(0)
            if item.layout():
                while item.layout().count():
                    w = item.layout().takeAt(0).widget()
                    if w:
                        w.deleteLater()

        if not top_items:
            lbl = QLabel("No sales data")
            lbl.setStyleSheet("color: black; font-weight: bold;")
            self.bars_area.addWidget(lbl)
            return

        # Handle different data formats
        if isinstance(top_items[0], tuple):
            if len(top_items[0]) == 2:
                # Format: (name, quantity)
                max_qty = max(qty for _, qty in top_items)
                for name, qty in top_items:
                    height_factor = float(qty) / float(max_qty) if max_qty else 0
                    self.bars_area.addLayout(
                        self._create_bar(name, int(qty), height_factor)
                    )
            elif len(top_items[0]) == 3:
                # Format: (name, quantity, revenue)
                max_qty = max(qty for _, qty, _ in top_items)
                for name, qty, revenue in top_items:
                    height_factor = float(qty) / float(max_qty) if max_qty else 0
                    self.bars_area.addLayout(
                        self._create_bar(name, int(qty), height_factor)
                    )

    def _create_bar(self, name, qty, height_factor):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignBottom)

        lbl_qty = QLabel(str(qty))
        lbl_qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_qty.setStyleSheet("color: black; font-weight: bold;")

        bar = QFrame()
        bar.setFixedWidth(50)
        bar.setFixedHeight(int(200 * height_factor))
        bar.setStyleSheet("background-color: #1E3A8A; border-radius: 5px;")

        lbl_name = QLabel(name)
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_name.setWordWrap(True)
        lbl_name.setStyleSheet("color: black; font-weight: bold;")

        layout.addWidget(lbl_qty)
        layout.addWidget(bar)
        layout.addWidget(lbl_name)
        return layout

    # ---------- FINANCIAL SUMMARY ----------
    def update_financial_summary(self, monthly_sales):
        target = 50000
        today = QDate.currentDate().day()
        progress = (monthly_sales / target) * 100 if target else 0
        projected = monthly_sales * (30 / max(today, 1))

        self.lbl_current.setText(f"₱ {monthly_sales:,.2f}")
        self.lbl_progress.setText(f"{progress:.1f}%")
        self.lbl_projected.setText(f"₱ {projected:,.2f}")

    def _summary_row(self, label, value_label):
        row = QHBoxLayout()

        lbl = QLabel(label)
        lbl.setStyleSheet("color: black; font-weight: bold;")

        value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        value_label.setStyleSheet("color: black;")

        row.addWidget(lbl)
        row.addWidget(value_label)
        return row


# ==========================================
# MAIN CONTAINER
# ==========================================
class MainSystemView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CartiMart System")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QWidget { background-color: #EFF4FF; } 
            QToolTip { background-color: #ffffff; color: #404040; border: 1px solid #cccccc; padding: 5px; border-radius: 3px; font-weight: bold; }
            QMessageBox { background-color: white; }
            QMessageBox QLabel { color: black; font-weight: bold; }
        """)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        sidebar = QWidget()
        sidebar.setFixedWidth(140)
        sidebar.setStyleSheet("background-color: #FFF455;")
        s_layout = QVBoxLayout()
        s_layout.setContentsMargins(0, 0, 0, 0)
        s_layout.setSpacing(0)
        sidebar.setLayout(s_layout)

        self.btn_logo = QPushButton("🛒\nCarti\nMart")
        self.btn_logo.setFixedSize(140, 120)
        self.btn_logo.setStyleSheet(
            "background-color: transparent; color: #1E3A8A; font-weight: bold; font-size: 14px; border: none;")
        s_layout.addWidget(self.btn_logo)
        s_layout.addSpacing(50)

        btn_style = "QPushButton { background-color: #1E3A8A; color: white; border: none; border-bottom: 1px solid #152b69; } QPushButton:hover { background-color: #2563EB; } QToolTip { background-color: white; color: #333; border: 1px solid #ccc; }"

        def create_sidebar_btn(text, tooltip_text):
            btn = QPushButton(text)
            btn.setFixedSize(140, 120)
            btn.setStyleSheet(btn_style)
            btn.setToolTip(tooltip_text)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            return btn

        self.btn_dash = create_sidebar_btn("Dashboard", "Overview")
        self.btn_pos = create_sidebar_btn("POS", "Point of Sale")
        self.btn_inv = create_sidebar_btn("Inventory", "Manage Items")
        self.btn_rep = create_sidebar_btn("Reports", "View Sales")

        s_layout.addWidget(self.btn_dash)
        s_layout.addWidget(self.btn_pos)
        s_layout.addWidget(self.btn_inv)
        s_layout.addWidget(self.btn_rep)
        s_layout.addStretch()
        main_layout.addWidget(sidebar)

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

        self.btn_logo.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_dash.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        self.btn_pos.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        self.btn_inv.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        self.btn_rep.clicked.connect(lambda: self.stack.setCurrentIndex(3))
"""
Main Controller for CartiMart POS System
Proper MVC Implementation with Domain Models and Services
"""

import sys
import datetime
import os
from PyQt6.QtWidgets import QApplication, QTableWidgetItem, QMessageBox
from PyQt6.QtGui import QPixmap

# Domain Models
from Model.product import Product
from Model.sale import Sale
from Model.user import User
#from Model.sale_item import SaleItem

# Services
from services.product_service import ProductService
from services.sale_service import SaleService
from services.user_service import UserService
from services.report_service import ReportService

# Views
from View.view_login import LoginView
from View.view_system import MainSystemView, TransactionHistoryDialog

# Repository
from repositories.database_repository import DatabaseRepository


class ProductImageManager:
    """Handles product image management - Service Layer"""

    def __init__(self):
        self.image_dir = "product_images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)

    def get_product_image_path(self, product_id, product_name):
        """Get image path for a product"""
        possible_paths = [
            os.path.join(self.image_dir, f"{product_id}.png"),
            os.path.join(self.image_dir, f"{product_id}.jpg"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.png"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.jpg"),
        ]

        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None


class AppController:
    """
    Main Application Controller - Proper MVC Implementation
    """

    def __init__(self):
        """Initialize application"""
        try:
            # Initialize data layer
            self.repository = DatabaseRepository()

            # Initialize business services
            self.product_service = ProductService(self.repository)
            self.sale_service = SaleService(self.repository)
            self.user_service = UserService(self.repository)
            self.report_service = ReportService(self.repository)
            self.image_manager = ProductImageManager()

            # Initialize view layer
            self.login_view = LoginView()

            # Application state
            self.current_user = None
            self.current_sale = None
            self.products = []
            self.main_window = None  # Initialize as None

            # Connect view signals
            self.login_view.login_btn.clicked.connect(self.handle_login)
            self.login_view.show()

            # DO NOT CALL: app.exec(), sys.exit(), or any event loop here!

        except Exception as e:
            print(f"Error initializing application: {e}")
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.critical(None, "Startup Error",
                                 f"Cannot start application: {str(e)}")
            sys.exit(1)

    # ==================================================
    # AUTHENTICATION
    # ==================================================

    def handle_login(self):
        """Handle user login using UserService - NO SUCCESS POPUP"""
        username = self.login_view.user_input.text()
        password = self.login_view.pass_input.text()

        try:
            # Use UserService for authentication
            user = self.user_service.authenticate_user(username, password)

            if not user:
                self.login_view.show_error("Invalid username or password")
                return

            # Store authenticated user
            self.current_user = user

            # NO SUCCESS MESSAGE - Just open main system directly
            self.open_main_system()

        except ValueError as e:
            self.login_view.show_error(str(e))

    def handle_logout(self):
        """Handle user logout - NO GOODBYE POPUP"""
        try:
            if not self.current_user:
                return

            username = self.current_user.username

            # Confirm logout
            reply = QMessageBox.question(
                self.main_window,
                "Confirm Logout",
                f"Are you sure you want to logout?\n\nUser: {username}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Clear application state
                self.clear_session_state()

                # Close main window
                self.main_window.close()

                # Show login screen again - NO GOODBYE MESSAGE
                self.show_login_screen()

        except Exception as e:
            print(f"Error during logout: {e}")
            QMessageBox.warning(None, "Logout Error", f"An error occurred: {str(e)}")

    def clear_session_state(self):
        """Clear all session-specific data"""
        self.current_user = None
        self.current_sale = None
        self.products = []

        if hasattr(self, 'main_window'):
            # Clear POS data
            if hasattr(self.main_window, 'page_pos'):
                self.main_window.page_pos.cart_table.setRowCount(0)
                self.main_window.page_pos.input_cash.clear()
                self.main_window.page_pos.search_input.clear()
                self.main_window.page_pos.lbl_grand_total.setText("Total Sale: ₱ 0.00")
                self.main_window.page_pos.lbl_subtotal.setText("₱ 0.00")
                self.main_window.page_pos.lbl_change.setText("₱ 0.00")
                self.main_window.page_pos.lbl_cart.setText("Cart(0)")

    def show_login_screen(self):
        self.login_view = LoginView()
        self.login_view.login_btn.clicked.connect(self.handle_login)
        self.login_view.show()

    # ==================================================
    # MAIN SYSTEM INITIALIZATION
    # ==================================================

    def open_main_system(self):
        """Open main system window - FIXED to prevent crashes"""
        print("\n" + "=" * 60)
        print("OPENING MAIN SYSTEM")
        print("=" * 60)

        # Close login window
        self.login_view.close()
        print("✓ Login window closed")

        # Create main window
        self.main_window = MainSystemView()
        self.main_window.controller = self
        print("✓ Main window created")

        # Load initial data
        self.load_products()
        print(f"✓ Products loaded: {len(self.products)}")

        # Setup POS interface
        self.render_pos_items()
        print("✓ POS rendered")

        # Connect all signals
        self.setup_connections()
        print("✓ Signals connected")

        # Setup POS category buttons
        self.setup_pos_category_buttons()
        print("✓ Category buttons configured")

        # Setup window close handler
        self.setup_window_close_handler()
        print("✓ Close handler setup")

        # ✅ CRITICAL FIX: Show window FIRST before any updates
        print("\n>>> SHOWING MAIN WINDOW <<<")
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

        # Force immediate processing to ensure window appears
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()
        print("✓ Main window is now visible")

        # Apply role-based permissions
        print(f"\nApplying permissions for: {self.current_user.role}")
        if self.current_user.role == "Cashier":
            # Cashier restrictions
            self.main_window.btn_dash.hide()
            self.main_window.btn_inv.hide()
            self.main_window.btn_rep.hide()
            self.main_window.stack.setCurrentIndex(1)  # POS page
            print("✓ Cashier mode activated")
        else:
            # Owner permissions
            self.main_window.stack.setCurrentIndex(0)  # Dashboard
            self.main_window.btn_pos.hide()
            print("✓ Owner mode activated")

            # ✅ CRITICAL FIX: Schedule updates AFTER window is shown
            # Use QTimer to delay updates until event loop is running
            from PyQt6.QtCore import QTimer
            print("\nScheduling dashboard updates...")

            # Schedule with delays to avoid crashes
            QTimer.singleShot(100, self._safe_update_dashboard)
            QTimer.singleShot(300, self._safe_update_reports)
            print("✓ Updates scheduled (will run after window is ready)")

        print("\n" + "=" * 60)
        print("✓ SYSTEM READY - WINDOW IS OPEN")
        print("=" * 60 + "\n")

    def setup_pos_category_buttons(self):
        """Setup POS category filter buttons - ADD THIS METHOD"""
        try:
            # This connects the button clicks to controller methods
            # The buttons are already styled in the view
            pass  # For now, it does nothing - connections are already done in setup_connections()
        except Exception as e:
            print(f"Error setting up category buttons: {e}")

    def setup_window_close_handler(self):
        """Setup handler for window close event"""
        self.main_window.closeEvent = self.handle_window_close

    def handle_window_close(self, event):
        """Handle application window close"""
        reply = QMessageBox.question(
            self.main_window,
            "Exit System",
            "Are you sure you want to exit the application?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.clear_session_state()
            event.accept()
        else:
            event.ignore()

    # ==================================================
    # PRODUCT MANAGEMENT
    # ==================================================

    def load_products(self):
        """Load all products using ProductService - WITH DATABASE FIX"""
        try:
            print("\n=== LOADING PRODUCTS ===")

            # IMPORTANT: Fix any negative stock FIRST
            print("Checking for negative stock in database...")
            fixed_count = self.product_service.fix_negative_stock_in_database()
            if fixed_count > 0:
                print(f"✓ Fixed {fixed_count} products with negative stock")

            # Now load products safely
            self.products = self.product_service.get_all_products()
            self.refresh_inventory_table()

            print(f"✓ Loaded {len(self.products)} products")

        except Exception as e:
            print(f"✗ Error loading products: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self.main_window, "Error", f"Failed to load products: {str(e)}")

    def add_product(self, product_data):
        """Add new product using ProductService"""
        try:
            # Use ProductService to create product
            product = self.product_service.create_product(
                name=product_data['name'],
                category=product_data['category'],
                price=product_data['price'],
                stock=product_data['stock'],
                expiry=product_data.get('expiry')
            )

            # Add to local list
            self.products.append(product)

            # Update views
            self.refresh_inventory_table()
            self.render_pos_items()

            QMessageBox.information(self.main_window, "Success", f"Product '{product.name}' added!")

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Error", str(e))
        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to add product: {str(e)}")

    def update_product(self, product_id, product_data):
        """Update existing product using ProductService"""
        try:
            # Update product using service
            updated_product = self.product_service.update_product(
                product_id=product_id,
                name=product_data['name'],
                category=product_data['category'],
                price=product_data['price'],
                stock=product_data['stock'],
                expiry=product_data.get('expiry')
            )

            if not updated_product:
                QMessageBox.warning(self.main_window, "Error", "Failed to update product")
                return

            # Update local list
            index = next((i for i, p in enumerate(self.products) if p.id == product_id), -1)
            if index >= 0:
                self.products[index] = updated_product

            # Update views
            self.refresh_inventory_table()
            self.render_pos_items()

            QMessageBox.information(self.main_window, "Success", "Product updated!")

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Error", str(e))
        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to update product: {str(e)}")

    def delete_product(self, product_id):
        """Delete product using ProductService"""
        try:
            # Find product
            product = next((p for p in self.products if p.id == product_id), None)
            if not product:
                QMessageBox.warning(self.main_window, "Error", "Product not found")
                return

            reply = QMessageBox.question(
                self.main_window,
                "Confirm Delete",
                f"Are you sure you want to delete '{product.name}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Delete using service
                success = self.product_service.delete_product(product_id)

                if success:
                    # Remove from local list
                    self.products = [p for p in self.products if p.id != product_id]

                    # Update views
                    self.refresh_inventory_table()
                    self.render_pos_items()

                    QMessageBox.information(self.main_window, "Success", "Product deleted!")
                else:
                    QMessageBox.warning(self.main_window, "Error", "Failed to delete product")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to delete product: {str(e)}")

    def refresh_inventory_table(self):
        """Refresh inventory table view with Product domain objects"""
        if not hasattr(self, 'main_window') or not hasattr(self, 'products'):
            return

        self.main_window.page_inv.clear_table()

        for product in self.products:
            self.main_window.page_inv.add_row(
                product.id,
                product.name,
                product.category,
                product.price,
                product.stock,
                product.expiry_date
            )

    # ==================================================
    # POINT OF SALE
    # ==================================================

    def render_pos_items(self, category_filter=None, search_text=""):
        """Render products in POS interface"""
        if not hasattr(self, 'products'):
            return

        self.main_window.page_pos.clear_grid()

        row = 0
        col = 0
        max_cols = 3
        item_count = 0

        for product in self.products:
            # Use Product model's business logic
            if product.stock <= 0:
                continue  # Out of stock

            if category_filter and product.category != category_filter:
                continue

            if search_text and search_text.lower() not in product.name.lower():
                continue

            # Get product image
            icon_path = self.image_manager.get_product_image_path(product.id, product.name)
            icon_pixmap = QPixmap(icon_path) if icon_path else None

            # Create product card
            card = self.main_window.page_pos.add_product_button(
                product.name,
                product.price,
                product.stock,
                row, col,
                icon_pixmap
            )

            # Connect click handler
            card.clicked.connect(lambda checked=False, pid=product.id:
                               self.add_to_cart(pid, 1))

            # Update layout
            col += 1
            if col >= max_cols:
                col = 0
                row += 1

            item_count += 1

        # Update item count display
        self.main_window.page_pos.update_item_count(item_count)

    def add_to_cart(self, product_id, quantity=1):
        """Add product to cart"""
        try:
            # Find product
            product = next((p for p in self.products if p.id == product_id), None)
            if not product:
                QMessageBox.warning(self.main_window, "Error", "Product not found")
                return

            # Create new sale if needed
            if not self.current_sale:
                self.current_sale = self.sale_service.create_sale(
                    cashier_id=self.current_user.id if self.current_user else None
                )

            # Add item using Sale model's business logic
            self.current_sale.add_item(product, quantity)

            # Update UI
            self.update_cart_display()
            self.recalculate_totals()

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Cannot Add Item", str(e))

    def update_cart_display(self):
        """Update cart table from Sale domain model"""
        table = self.main_window.page_pos.cart_table
        table.setRowCount(0)

        if not self.current_sale:
            return

        for item in self.current_sale.items:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(item.product.name))
            table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            table.setItem(row, 2, QTableWidgetItem(f"{item.subtotal:.2f}"))
            table.setItem(row, 3, QTableWidgetItem(f"{item.unit_price:.2f}"))
            table.setItem(row, 4, QTableWidgetItem(str(item.product.id)))

        # Update cart header
        item_count = self.current_sale.get_item_count() if self.current_sale else 0
        self.main_window.page_pos.update_cart_header(item_count)

    def change_cart_quantity(self, delta):
        """Change quantity of selected cart item"""
        if not self.current_sale:
            return

        table = self.main_window.page_pos.cart_table
        current_row = table.currentRow()

        if current_row < 0:
            return

        product_id = int(table.item(current_row, 4).text())

        try:
            # Get current quantity
            current_qty = int(table.item(current_row, 1).text())
            new_qty = current_qty + delta

            # Update using Sale model's business logic
            if new_qty <= 0:
                self.current_sale.remove_item(product_id)
            else:
                self.current_sale.update_quantity(product_id, new_qty)

            # Update UI
            self.update_cart_display()
            self.recalculate_totals()

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Cannot Change Quantity", str(e))

    def clear_cart(self):
        """Clear current sale"""
        self.current_sale = None
        self.main_window.page_pos.cart_table.setRowCount(0)
        self.recalculate_totals()

    def handle_checkout(self):
        """Process checkout with proper stock updates - FIXED VERSION"""
        try:
            print("\n" + "=" * 50)
            print("CHECKOUT PROCESS STARTED")
            print("=" * 50)

            # 1. Validate sale exists
            if not self.current_sale or self.current_sale.is_empty():
                QMessageBox.warning(self.main_window, "Cart Empty", "No items to checkout!")
                return

            print(f"Sale ID: {self.current_sale.transaction_id}")
            print(f"Items in cart: {len(self.current_sale.items)}")

            # 2. Get cash amount
            try:
                cash_text = self.main_window.page_pos.input_cash.text()
                cash_given = float(cash_text)
                print(f"Cash given: {cash_given}")
            except ValueError:
                QMessageBox.warning(self.main_window, "Invalid Cash", "Please enter a valid amount.")
                return

            # 3. Process payment
            try:
                print(f"Processing payment... Total: {self.current_sale.total}")
                change = self.current_sale.process_payment(cash_given)
                print(f"Payment successful. Change: {change}")
                print(f"Sale cash_received updated to: {self.current_sale.cash_received}")
            except ValueError as e:
                QMessageBox.warning(self.main_window, "Checkout Error", str(e))
                return

            # 4. Update product stocks BEFORE processing sale
            print("\nUpdating product stocks...")
            for item in self.current_sale.items:
                print(f"  - {item.product.name}: reducing stock by {item.quantity}")
                try:
                    # Update stock through product service
                    self.product_service.update_product_stock(
                        item.product.id,
                        -item.quantity  # Negative to reduce stock
                    )
                    print(f"    ✓ Stock updated for {item.product.name}")
                except ValueError as e:
                    QMessageBox.warning(self.main_window, "Stock Error", str(e))
                    return
                except Exception as e:
                    print(f"    ✗ Error updating stock: {e}")
                    QMessageBox.warning(self.main_window, "Stock Error", f"Failed to update stock: {str(e)}")
                    return

            # 5. Process sale through service
            print("\nProcessing sale through SaleService...")
            sale_id = self.sale_service.process_sale(self.current_sale)

            print(f"Sale ID returned from service: {sale_id}")

            if sale_id:
                print("✓ Sale processed successfully!")

                # Success - show receipt
                QMessageBox.information(
                    self.main_window,
                    "Success",
                    f"Transaction {self.current_sale.transaction_id} Completed!\n"
                    f"Total: ₱ {self.current_sale.total:,.2f}\n"
                    f"Cash: ₱ {cash_given:,.2f}\n"
                    f"Change: ₱ {change:,.2f}"
                )

                # Reset for next sale
                self.current_sale = None
                self.main_window.page_pos.cart_table.setRowCount(0)
                self.main_window.page_pos.input_cash.clear()
                self.recalculate_totals()

                # Refresh data
                print("\nRefreshing products and views...")
                self.load_products()
                self.render_pos_items()

                # Update analytics for owners
                print(f"\nCurrent user role: {self.current_user.role if self.current_user else 'No user'}")
                if self.current_user and self.current_user.role == "Owner":
                    print("Updating dashboard and reports for Owner...")
                    self.update_dashboard_stats()
                    self.update_reports()
                    print("✓ Dashboard and reports updated")
                else:
                    print("User is Cashier, skipping dashboard update")

                print("\n" + "=" * 50)
                print("CHECKOUT PROCESS COMPLETED SUCCESSFULLY")
                print("=" * 50 + "\n")

            else:
                print("✗ Sale processing failed!")
                QMessageBox.critical(self.main_window, "Error",
                                     "Failed to record sale! Check console for details.")

        except Exception as e:
            print(f"\n" + "=" * 50)
            print("UNEXPECTED CHECKOUT ERROR")
            print("=" * 50)
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self.main_window, "System Error",
                                 f"Unexpected error during checkout: {str(e)}")

    def recalculate_totals(self):
        """Recalculate totals from Sale domain model"""
        if not self.current_sale:
            total = 0.0
            item_count = 0
        else:
            total = self.current_sale.total
            item_count = self.current_sale.get_item_count()

        # Update UI
        self.main_window.page_pos.lbl_grand_total.setText(f"Total Sale: ₱ {total:,.2f}")
        self.main_window.page_pos.lbl_subtotal.setText(f"₱ {total:,.2f}")

        # Update cart header
        self.main_window.page_pos.update_cart_header(item_count)

        # Calculate change
        try:
            cash_text = self.main_window.page_pos.input_cash.text()
            cash = float(cash_text) if cash_text else 0.0
            change = cash - total if cash > total else 0.0
            self.main_window.page_pos.lbl_change.setText(f"₱ {change:,.2f}")
        except ValueError:
            self.main_window.page_pos.lbl_change.setText("₱ 0.00")

    def handle_search(self, text):
        """Handle product search in POS"""
        self.render_pos_items(category_filter=None, search_text=text)

    # ==================================================
    # DASHBOARD & ANALYTICS
    # ==================================================

    """
    Controller Fixes - Dashboard and Reports Updates
    ONLY THE FIXED METHODS - Replace these in your controller.py
    """

    """
    Controller Fixes - Dashboard and Reports Updates
    ONLY THE FIXED METHODS - Replace these in your controller.py
    """

    def update_dashboard_stats(self):
        """
        Enhanced dashboard statistics update with comprehensive business logic.
        Follows proper MVC: Controller does calculations, View does display.
        FIXED: Removed self.model references, uses self.repository instead
        """
        try:
            print("\n" + "=" * 60)
            print("UPDATING DASHBOARD - ENHANCED VERSION")
            print("=" * 60)

            # ====================================================================
            # STEP 1: DATA COLLECTION (Repository Layer)
            # ====================================================================
            today = datetime.datetime.now().date()

            # Get raw data from repository (NOT self.model)
            raw_today_sales = self.repository.get_raw_sales_by_date(today)
            raw_recent_days = self.repository.get_raw_daily_sales_summary(days=4)
            raw_low_stock = self.repository.get_raw_products_by_stock_level(max_stock=5)
            raw_out_of_stock = self.repository.get_raw_products_by_stock_level(max_stock=0)
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_recent_sales = self.repository.get_sales_by_date_range(today, today)

            print(f"📊 Data collected:")
            print(f"  - Today's sales: {len(raw_today_sales)} transactions")
            print(f"  - Recent days: {len(raw_recent_days)} days")
            print(f"  - Low stock items: {len(raw_low_stock)}")
            print(f"  - Recent sales: {len(raw_recent_sales)}")

            # ====================================================================
            # STEP 2: BUSINESS CALCULATIONS (Controller Logic)
            # ====================================================================

            # --- SALES CARD CALCULATIONS ---
            today_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0
            print(f"\n💰 Sales Calculations:")
            print(f"  - Today's total: ₱{today_sales:,.2f}")

            # Calculate average of last 3 days (excluding today)
            avg_recent_sales = 0.0
            if len(raw_recent_days) > 1:
                recent_sales_excluding_today = [float(day[2]) for day in raw_recent_days[1:]]
                avg_recent_sales = sum(recent_sales_excluding_today) / len(
                    recent_sales_excluding_today) if recent_sales_excluding_today else 0
                print(f"  - Avg last 3 days: ₱{avg_recent_sales:,.2f}")

            # Calculate sales performance metrics
            sales_change = 0
            if avg_recent_sales > 0:
                sales_change = ((today_sales - avg_recent_sales) / avg_recent_sales) * 100
                print(f"  - Change: {sales_change:+.1f}%")

            # Business Decision: Determine performance indicators
            change_symbol = "↑" if sales_change >= 0 else "↓"
            change_color = "#10B981" if sales_change >= 0 else "#EF4444"

            # Format subtitle based on performance
            if avg_recent_sales > 0:
                subtitle_text = f"{change_symbol} {abs(sales_change):.1f}% vs 3-day avg"
            else:
                subtitle_text = "First sale today!"

            print(f"  - Display: {subtitle_text} (color: {change_color})")

            # --- STOCK CARD CALCULATIONS ---
            print(f"\n📦 Stock Calculations:")

            # Categorize stock issues by severity
            critical_items = []
            warning_items = []

            for product in raw_low_stock:
                stock = product[4]
                if stock == 0:
                    critical_items.append(product)
                elif stock <= 5:
                    warning_items.append(product)

            # Count alerts
            low_stock_count = len(warning_items)
            out_of_stock_count = len(critical_items)
            total_alerts = low_stock_count + out_of_stock_count

            print(f"  - Out of stock: {out_of_stock_count} items")
            print(f"  - Low stock (1-5): {low_stock_count} items")
            print(f"  - Total alerts: {total_alerts}")

            # Business Decision: Determine urgency color
            if total_alerts == 0:
                alert_subtitle = "All items in stock ✓"
                alert_color = "#10B981"
            elif out_of_stock_count > 0:
                alert_subtitle = f"🔴 {out_of_stock_count} out, {low_stock_count} low"
                alert_color = "#EF4444"
            else:
                alert_subtitle = f"⚠️ {low_stock_count} items need restocking"
                alert_color = "#F59E0B"

            print(f"  - Display: {alert_subtitle} (color: {alert_color})")

            # --- INVENTORY VALUE CALCULATIONS ---
            print(f"\n💎 Inventory Calculations:")

            # Calculate total inventory value
            inventory_value = sum(
                float(category[3]) for category in raw_inventory_value
            ) if raw_inventory_value else 0.0

            # Count categories with stock
            active_categories = len([cat for cat in raw_inventory_value if cat[1] > 0])

            print(f"  - Total value: ₱{inventory_value:,.2f}")
            print(f"  - Active categories: {active_categories}")

            # Format subtitle
            inventory_subtitle = f"{active_categories} categories" if active_categories > 0 else "No stock"

            # --- TRANSACTION COUNT ---
            transaction_count = len(raw_recent_sales)
            print(f"\n📋 Transactions today: {transaction_count}")

            # ====================================================================
            # STEP 3: UPDATE VIEW (Tell View WHAT to display)
            # ====================================================================
            print(f"\n🎨 Updating UI...")

            # Update Sales Card
            self.main_window.page_dash.card_sales.update_data(
                f"₱ {today_sales:,.2f}",
                subtitle_text,
                change_color
            )
            print(f"  ✓ Sales card updated")

            # Update Stock Alerts Card
            self.main_window.page_dash.card_stock.update_data(
                str(total_alerts),
                alert_subtitle,
                alert_color
            )
            print(f"  ✓ Stock card updated")

            # Update Inventory Value Card
            self.main_window.page_dash.card_inventory_value.update_data(
                f"₱ {inventory_value:,.2f}",
                inventory_subtitle,
                "#3B82F6"
            )
            print(f"  ✓ Inventory value card updated")

            # Update Recent Transactions Table
            self.update_recent_transactions_table(raw_recent_sales)
            print(f"  ✓ Transactions table updated")

            # ====================================================================
            # STEP 4: ADDITIONAL ANALYTICS (Optional - for detailed popups)
            # ====================================================================

            # Store detailed data for popup dialogs
            self.dashboard_analytics = {
                'today_sales': today_sales,
                'avg_recent_sales': avg_recent_sales,
                'sales_change': sales_change,
                'transaction_count': transaction_count,
                'critical_items': critical_items,
                'warning_items': warning_items,
                'inventory_value': inventory_value,
                'active_categories': active_categories
            }

            print(f"\n" + "=" * 60)
            print("✅ DASHBOARD UPDATE COMPLETE")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n❌ ERROR updating dashboard: {e}")
            import traceback
            traceback.print_exc()


    def update_reports(self):
        """Update reports page - COMPLETE VERSION with all KPIs"""
        try:
            print("\n" + "=" * 60)
            print("UPDATING REPORTS PAGE")
            print("=" * 60)

            # Get current date range
            from datetime import datetime
            today = datetime.now()
            start_of_month = today.replace(day=1).date()
            end_of_month = today.date()

            print(f"Date range: {start_of_month} to {end_of_month}")
            print(f"Day of month: {today.day}")

            # =====================================================
            # GET ALL DATA FROM DATABASE
            # =====================================================

            # 1. Monthly sales data
            monthly_sales_data = self.report_service.get_monthly_sales(start_of_month, end_of_month)
            total_monthly = sum(sale.total_amount for sale in monthly_sales_data)
            transaction_count = len(monthly_sales_data)

            print(f"Monthly sales: ₱{total_monthly:,.2f} from {transaction_count} transactions")

            # 2. Top products with revenue and quantity
            top_products_raw = self.repository.get_raw_top_selling_products(
                limit=10,  # Get top 10
                start_date=start_of_month,
                end_date=end_of_month
            )

            print(f"\nTop products from DB:")
            top_products = []
            for product in top_products_raw:
                if len(product) >= 3:
                    name = product[0]
                    qty_sold = int(product[1])
                    revenue = float(product[2])

                    top_products.append({
                        'name': name,
                        'quantity_sold': qty_sold,
                        'revenue': revenue
                    })
                    print(f"  - {name}: {qty_sold} sold, ₱{revenue:,.2f}")

            # 3. Category sales with details
            category_sales_raw = self.repository.get_raw_sales_by_category(
                start_of_month,
                end_of_month
            )

            print(f"\nCategory sales from DB:")
            category_sales = {}
            for cat in category_sales_raw:
                if len(cat) >= 4:
                    category_name = cat[0] if cat[0] else "Uncategorized"
                    transaction_count_cat = int(cat[1]) if cat[1] else 0
                    items_sold = int(cat[2]) if cat[2] else 0
                    revenue = float(cat[3]) if cat[3] else 0.0

                    category_sales[category_name] = {
                        'transaction_count': transaction_count_cat,
                        'items_sold': items_sold,
                        'revenue': revenue
                    }
                    print(f"  - {category_name}: {items_sold} items, ₱{revenue:,.2f}")

            # 4. Calculate additional metrics
            daily_sales_avg = total_monthly / today.day if today.day > 0 else 0

            # Calculate days remaining in month
            if today.month == 12:
                days_in_month = 31
            else:
                next_month = today.replace(month=today.month + 1, day=1)
                days_in_month = (next_month - today.replace(day=1)).days

            days_remaining = days_in_month - today.day
            projected_end_of_month = total_monthly + (daily_sales_avg * days_remaining)

            print(f"\nCalculated metrics:")
            print(f"  Daily average: ₱{daily_sales_avg:,.2f}")
            print(f"  Days in month: {days_in_month}")
            print(f"  Days remaining: {days_remaining}")
            print(f"  Projected end of month: ₱{projected_end_of_month:,.2f}")

            # =====================================================
            # PREPARE COMPLETE ANALYTICS DATA
            # =====================================================

            analytics_data = {
                'monthly_sales': total_monthly,
                'transaction_count': transaction_count,
                'daily_average': daily_sales_avg,
                'projected_sales': projected_end_of_month,
                'top_products': top_products,
                'category_data': category_sales,
                'day_of_month': today.day,
                'days_in_month': days_in_month
            }

            print(f"\nAnalytics data prepared:")
            print(f"  Keys: {list(analytics_data.keys())}")
            print(f"  Top products: {len(top_products)}")
            print(f"  Categories: {len(category_sales)}")

            # =====================================================
            # UPDATE REPORTS PAGE
            # =====================================================

            print(f"\nCalling page_rep.update_financial_summary...")
            self.main_window.page_rep.update_financial_summary(total_monthly, analytics_data)

            # =====================================================
            # UPDATE BAR CHART
            # =====================================================

            if top_products:
                # Prepare chart data (name, revenue)
                chart_data = [(p['name'], p['revenue']) for p in top_products[:5]]
                print(f"\nUpdating bar chart: {len(chart_data)} products")
                self.main_window.page_rep.update_bar_graph_with_prices(chart_data)

            # =====================================================
            # UPDATE PERFORMANCE TABLE
            # =====================================================

            if top_products:
                print(f"\nPreparing table data for {len(top_products)} products...")
                table_data = []

                for product in top_products[:10]:  # Show top 10 in table
                    # Find matching product to get current stock status
                    matching_product = next(
                        (p for p in self.products if p.name == product['name']),
                        None
                    )

                    # Determine status
                    if matching_product:
                        stock = matching_product.stock
                        if stock == 0:
                            status = "Out of Stock"
                        elif stock <= 5:
                            status = "Low Stock"
                        else:
                            status = "In Stock"
                        price_str = f"₱ {matching_product.price:,.2f}"
                    else:
                        status = "Unknown"
                        stock = 0
                        price_str = "₱ 0.00"

                    # Add to table: [name, status, price, qty_sold]
                    table_data.append([
                        product['name'],
                        status,
                        price_str,
                        str(product['quantity_sold'])
                    ])

                    print(f"  - {product['name']}: {status}, {price_str}, {product['quantity_sold']} sold")

                # Update table
                print(f"\nUpdating table with {len(table_data)} rows...")
                self.main_window.page_rep.update_table_data(table_data)

            # =====================================================
            # FORCE GUI UPDATE
            # =====================================================

            print("\nForcing GUI refresh...")
            self.main_window.page_rep.update()
            self.main_window.page_rep.repaint()
            QApplication.processEvents()

            print("=" * 60)
            print("✓ REPORTS UPDATE COMPLETE")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n✗ ERROR UPDATING REPORTS:")
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {e}")
            import traceback
            traceback.print_exc()

    def update_recent_transactions_table(self, transactions):
        """
        Update dashboard transaction table - FIXED to handle tuples

        Args:
            transactions: List of tuples from database (not objects)
            Tuple format: (sale_id, transaction_id, total_amount, sale_time,
                           cash_received, change_amount, username, items_summary)
        """
        table = self.main_window.page_dash.dash_table
        table.setRowCount(0)

        if not transactions:
            print("  No transactions to display")
            return

        print(f"\n📋 Updating dashboard table with {len(transactions)} transactions...")

        for i, transaction in enumerate(transactions[:5]):  # Show only last 5
            try:
                # Validate tuple length
                if len(transaction) < 8:
                    print(f"  ⚠ Transaction {i} incomplete: {len(transaction)} fields")
                    continue

                # Extract data from tuple
                sale_id = transaction[0]
                transaction_id = transaction[1]
                total_amount = float(transaction[2])
                sale_time = transaction[3]
                cash_received = transaction[4]
                change_amount = transaction[5]
                username = transaction[6]
                items_summary = transaction[7] if transaction[7] else "No items"

                # Format time - handle different types
                if isinstance(sale_time, str):
                    # String format: "2024-12-21 14:30:45"
                    time_str = sale_time[11:19] if len(sale_time) > 10 else sale_time[:8]
                elif hasattr(sale_time, 'strftime'):
                    # Datetime object
                    time_str = sale_time.strftime("%H:%M:%S")
                else:
                    time_str = "--:--:--"

                # Format items display
                if items_summary and len(items_summary) > 50:
                    items_display = items_summary[:50] + "..."
                else:
                    items_display = items_summary if items_summary else "No items"

                # Insert row into table
                row = table.rowCount()
                table.insertRow(row)
                table.setItem(row, 0, QTableWidgetItem(time_str))
                table.setItem(row, 1, QTableWidgetItem(str(transaction_id)))
                table.setItem(row, 2, QTableWidgetItem(items_display))
                table.setItem(row, 3, QTableWidgetItem(f"₱ {total_amount:.2f}"))

            except Exception as e:
                print(f"  ✗ Error adding transaction {i}: {e}")
                continue

        print(f"✓ Dashboard table updated: {table.rowCount()} rows displayed")

    def update_dashboard_stats(self):
        """
        Enhanced dashboard statistics update with comprehensive business logic.
        Follows proper MVC: Controller does calculations, View does display.
        FIXED: Removed self.model references, uses self.repository instead
        """
        try:
            print("\n" + "=" * 60)
            print("UPDATING DASHBOARD - FIXED VERSION")
            print("=" * 60)

            # ====================================================================
            # STEP 1: DATA COLLECTION (Repository Layer)
            # ====================================================================
            today = datetime.datetime.now().date()

            # Get raw data from repository (returns tuples, not objects)
            raw_today_sales = self.repository.get_raw_sales_by_date(today)
            raw_recent_days = self.repository.get_raw_daily_sales_summary(days=4)
            raw_low_stock = self.repository.get_raw_products_by_stock_level(max_stock=5)
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_recent_sales = self.repository.get_sales_by_date_range(today, today)

            print(f"📊 Data collected:")
            print(f"  - Today's sales: {len(raw_today_sales)} records")
            print(f"  - Recent days: {len(raw_recent_days)} days")
            print(f"  - Low stock items: {len(raw_low_stock)}")
            print(f"  - Recent sales: {len(raw_recent_sales)}")

            # ====================================================================
            # STEP 2: BUSINESS CALCULATIONS
            # ====================================================================

            # --- SALES CALCULATIONS ---
            today_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0
            print(f"\n💰 Sales Calculations:")
            print(f"  - Today's total: ₱{today_sales:,.2f}")

            # Calculate 3-day average (excluding today)
            avg_recent_sales = 0.0
            if len(raw_recent_days) > 1:
                recent_sales_excluding_today = [float(day[2]) for day in raw_recent_days[1:]]
                avg_recent_sales = sum(recent_sales_excluding_today) / len(
                    recent_sales_excluding_today) if recent_sales_excluding_today else 0
                print(f"  - Avg last 3 days: ₱{avg_recent_sales:,.2f}")

            # Calculate performance
            sales_change = 0
            if avg_recent_sales > 0:
                sales_change = ((today_sales - avg_recent_sales) / avg_recent_sales) * 100
                print(f"  - Change: {sales_change:+.1f}%")

            # Determine display
            change_symbol = "↑" if sales_change >= 0 else "↓"
            change_color = "#10B981" if sales_change >= 0 else "#EF4444"

            if avg_recent_sales > 0:
                subtitle_text = f"{change_symbol} {abs(sales_change):.1f}% vs 3-day avg"
            else:
                subtitle_text = "First sale today!"

            # --- STOCK CALCULATIONS ---
            print(f"\n📦 Stock Calculations:")

            critical_items = []  # Stock = 0
            warning_items = []  # Stock 1-5

            for product in raw_low_stock:
                stock = product[4]
                if stock == 0:
                    critical_items.append(product)
                elif stock <= 5:
                    warning_items.append(product)

            low_stock_count = len(warning_items)
            out_of_stock_count = len(critical_items)
            total_alerts = low_stock_count + out_of_stock_count

            print(f"  - Out of stock: {out_of_stock_count}")
            print(f"  - Low stock: {low_stock_count}")
            print(f"  - Total alerts: {total_alerts}")

            # Determine alert display
            if total_alerts == 0:
                alert_subtitle = "All items in stock ✓"
                alert_color = "#10B981"
            elif out_of_stock_count > 0:
                alert_subtitle = f"🔴 {out_of_stock_count} out, {low_stock_count} low"
                alert_color = "#EF4444"
            else:
                alert_subtitle = f"⚠️ {low_stock_count} items need restocking"
                alert_color = "#F59E0B"

            # --- INVENTORY VALUE ---
            print(f"\n💎 Inventory Calculations:")

            inventory_value = sum(
                float(category[3]) for category in raw_inventory_value
            ) if raw_inventory_value else 0.0

            active_categories = len([cat for cat in raw_inventory_value if cat[1] > 0])

            print(f"  - Total value: ₱{inventory_value:,.2f}")
            print(f"  - Active categories: {active_categories}")

            inventory_subtitle = f"{active_categories} categories" if active_categories > 0 else "No stock"

            # --- TRANSACTION COUNT ---
            transaction_count = len(raw_recent_sales)
            print(f"\n📋 Transactions today: {transaction_count}")

            # ====================================================================
            # STEP 3: UPDATE VIEW
            # ====================================================================
            print(f"\n🎨 Updating UI...")

            # Update Sales Card
            self.main_window.page_dash.card_sales.update_data(
                f"₱ {today_sales:,.2f}",
                subtitle_text,
                change_color
            )
            print(f"  ✓ Sales card updated")

            # Update Stock Alerts Card
            self.main_window.page_dash.card_stock.update_data(
                str(total_alerts),
                alert_subtitle,
                alert_color
            )
            print(f"  ✓ Stock card updated")

            # Update Inventory Value Card
            self.main_window.page_dash.card_inventory_value.update_data(
                f"₱ {inventory_value:,.2f}",
                inventory_subtitle,
                "#3B82F6"
            )
            print(f"  ✓ Inventory value card updated")

            # Update Recent Transactions Table - FIXED to handle tuples
            self.update_recent_transactions_table(raw_recent_sales)
            print(f"  ✓ Transactions table updated")

            # ====================================================================
            # STEP 4: STORE ANALYTICS DATA
            # ====================================================================

            self.dashboard_analytics = {
                'today_sales': today_sales,
                'avg_recent_sales': avg_recent_sales,
                'sales_change': sales_change,
                'transaction_count': transaction_count,
                'critical_items': critical_items,
                'warning_items': warning_items,
                'inventory_value': inventory_value,
                'active_categories': active_categories
            }

            print(f"\n" + "=" * 60)
            print("✅ DASHBOARD UPDATE COMPLETE")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n❌ ERROR updating dashboard: {e}")
            import traceback
            traceback.print_exc()

    def show_sales_details(self):
        """
        Enhanced sales details popup - FIXED VERSION
        Handles raw tuple data from repository
        """
        try:
            # Ensure analytics exist
            if not hasattr(self, 'dashboard_analytics'):
                print("Dashboard analytics not found, updating...")
                self.update_dashboard_stats()

            if not hasattr(self, 'dashboard_analytics'):
                QMessageBox.warning(
                    self.main_window,
                    "Data Not Available",
                    "Please wait for dashboard to load."
                )
                return

            analytics = self.dashboard_analytics

            # Get additional data
            today = datetime.datetime.now().date()
            yesterday = today - datetime.timedelta(days=1)

            # Get raw data (tuples)
            raw_yesterday_sales = self.repository.get_raw_sales_by_date(yesterday)
            yesterday_sales = sum(float(sale[0]) for sale in raw_yesterday_sales) if raw_yesterday_sales else 0.0

            raw_weekly_sales = self.repository.get_sales_by_date_range(
                today - datetime.timedelta(days=7),
                today
            )
            raw_monthly_sales = self.repository.get_sales_by_date_range(
                today.replace(day=1),
                today
            )

            weekly_sales = sum(float(sale[2]) for sale in raw_weekly_sales) if raw_weekly_sales else 0.0
            monthly_sales = sum(float(sale[2]) for sale in raw_monthly_sales) if raw_monthly_sales else 0.0

            # Calculate metrics
            avg_transaction = analytics['today_sales'] / analytics['transaction_count'] if analytics[
                                                                                               'transaction_count'] > 0 else 0

            # Build report
            details = "📊 COMPREHENSIVE SALES ANALYTICS\n"
            details += "═" * 50 + "\n\n"

            details += "📈 Sales Performance:\n"
            details += f"• Today: ₱ {analytics['today_sales']:,.2f}\n"
            details += f"• Yesterday: ₱ {yesterday_sales:,.2f}\n"
            details += f"• This Week: ₱ {weekly_sales:,.2f}\n"
            details += f"• This Month: ₱ {monthly_sales:,.2f}\n\n"

            details += "📊 Transaction Metrics:\n"
            details += f"• Total Transactions: {analytics['transaction_count']}\n"
            details += f"• Average Transaction: ₱ {avg_transaction:,.2f}\n"

            if yesterday_sales > 0:
                daily_change = ((analytics['today_sales'] - yesterday_sales) / yesterday_sales) * 100
                details += f"• Daily Change: {daily_change:+.1f}%\n"

            if analytics['avg_recent_sales'] > 0:
                details += f"• vs 3-Day Avg: {analytics['sales_change']:+.1f}%\n"

            QMessageBox.information(self.main_window, "Sales Analytics", details)

        except Exception as e:
            print(f"Error showing sales details: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.warning(
                self.main_window,
                "Error",
                "Unable to load sales details. Please try again."
            )

    def show_low_stock_details(self):
        """Enhanced stock alerts popup - Already correct, no self.model references"""
        try:
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics
            critical_items = analytics['critical_items']
            warning_items = analytics['warning_items']

            details = "⚠️ STOCK ALERT DETAILS\n"
            details += "═" * 50 + "\n\n"

            if critical_items:
                details += "🔴 CRITICAL - OUT OF STOCK:\n"
                details += "Action Required: Restock immediately\n\n"
                for product in critical_items[:10]:
                    product_id, name, category, price, stock, expiry = product
                    details += f"• {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Last Price: ₱ {float(price):,.2f}\n"
                    details += f"  Status: SOLD OUT (0 units)\n\n"

            if warning_items:
                details += "🟡 WARNING - LOW STOCK:\n"
                details += "Action Required: Plan restocking\n\n"
                for product in warning_items[:10]:
                    product_id, name, category, price, stock, expiry = product

                    if stock <= 2:
                        urgency = "🔴 CRITICAL"
                    elif stock <= 3:
                        urgency = "🟠 HIGH"
                    else:
                        urgency = "🟡 MEDIUM"

                    details += f"{urgency} {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Current Stock: {stock} units\n"
                    details += f"  Price: ₱ {float(price):,.2f}\n\n"

            total_alerts = len(critical_items) + len(warning_items)
            details += "📋 SUMMARY:\n"
            details += f"• Total Alerts: {total_alerts} items\n"
            details += f"• Out of Stock: {len(critical_items)} items\n"
            details += f"• Low Stock (1-5): {len(warning_items)} items\n\n"
            details += "💡 Recommendation: Review and restock critical items first."

            if critical_items:
                QMessageBox.warning(self.main_window, "⚠️ URGENT STOCK ALERTS", details)
            else:
                QMessageBox.information(self.main_window, "Stock Alerts", details)

        except Exception as e:
            print(f"Error showing stock details: {e}")

    def show_inventory_value_details(self):
        """Enhanced inventory value popup - FIXED: Uses self.repository"""
        try:
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics

            # Get detailed inventory data from repository
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_products = self.repository.get_all_products()

            # Calculate category totals
            category_totals = {}
            for category, item_count, total_stock, category_value in raw_inventory_value:
                category_totals[category] = {
                    'value': float(category_value),
                    'items': item_count,
                    'stock': total_stock
                }

            # Identify high-value items
            high_value_items = []
            for product in raw_products:
                product_id, name, category, price, stock, expiry = product
                item_value = float(price) * stock
                if item_value > 1000:
                    high_value_items.append((name, item_value, stock))

            high_value_items.sort(key=lambda x: x[1], reverse=True)

            # Calculate metrics
            total_value = analytics['inventory_value']
            avg_item_value = total_value / len(raw_products) if raw_products else 0

            # Build detailed report
            details = "💰 INVENTORY VALUE ANALYSIS\n"
            details += "═" * 50 + "\n\n"

            details += "📦 Overall Inventory:\n"
            details += f"• Total Value: ₱ {total_value:,.2f}\n"
            details += f"• Total Items: {len(raw_products)}\n"
            details += f"• Average Item Value: ₱ {avg_item_value:,.2f}\n"
            details += f"• Active Categories: {analytics['active_categories']}\n\n"

            details += "📊 Value by Category:\n"
            for category, data in sorted(category_totals.items(), key=lambda x: x[1]['value'], reverse=True):
                percentage = (data['value'] / total_value * 100) if total_value > 0 else 0
                details += f"• {category}: ₱ {data['value']:,.2f} ({percentage:.1f}%)\n"
                details += f"  {data['items']} items | {data['stock']} total units\n"

            if high_value_items:
                details += "\n🏆 High-Value Items (>₱1,000):\n"
                for name, value, stock in high_value_items[:5]:
                    details += f"• {name}\n"
                    details += f"  Value: ₱ {value:,.2f} | Stock: {stock} units\n"

            QMessageBox.information(self.main_window, "Inventory Value Analysis", details)

        except Exception as e:
            print(f"Error showing inventory details: {e}")

    def show_low_stock_details(self):
        """Enhanced stock alerts popup - Already correct, no self.model references"""
        try:
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics
            critical_items = analytics['critical_items']
            warning_items = analytics['warning_items']

            details = "⚠️ STOCK ALERT DETAILS\n"
            details += "═" * 50 + "\n\n"

            if critical_items:
                details += "🔴 CRITICAL - OUT OF STOCK:\n"
                details += "Action Required: Restock immediately\n\n"
                for product in critical_items[:10]:
                    product_id, name, category, price, stock, expiry = product
                    details += f"• {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Last Price: ₱ {float(price):,.2f}\n"
                    details += f"  Status: SOLD OUT (0 units)\n\n"

            if warning_items:
                details += "🟡 WARNING - LOW STOCK:\n"
                details += "Action Required: Plan restocking\n\n"
                for product in warning_items[:10]:
                    product_id, name, category, price, stock, expiry = product

                    if stock <= 2:
                        urgency = "🔴 CRITICAL"
                    elif stock <= 3:
                        urgency = "🟠 HIGH"
                    else:
                        urgency = "🟡 MEDIUM"

                    details += f"{urgency} {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Current Stock: {stock} units\n"
                    details += f"  Price: ₱ {float(price):,.2f}\n\n"

            total_alerts = len(critical_items) + len(warning_items)
            details += "📋 SUMMARY:\n"
            details += f"• Total Alerts: {total_alerts} items\n"
            details += f"• Out of Stock: {len(critical_items)} items\n"
            details += f"• Low Stock (1-5): {len(warning_items)} items\n\n"
            details += "💡 Recommendation: Review and restock critical items first."

            if critical_items:
                QMessageBox.warning(self.main_window, "⚠️ URGENT STOCK ALERTS", details)
            else:
                QMessageBox.information(self.main_window, "Stock Alerts", details)

        except Exception as e:
            print(f"Error showing stock details: {e}")

    def show_inventory_value_details(self):
        """Enhanced inventory value popup - FIXED: Uses self.repository"""
        try:
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics

            # Get detailed inventory data from repository
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_products = self.repository.get_all_products()

            # Calculate category totals
            category_totals = {}
            for category, item_count, total_stock, category_value in raw_inventory_value:
                category_totals[category] = {
                    'value': float(category_value),
                    'items': item_count,
                    'stock': total_stock
                }

            # Identify high-value items
            high_value_items = []
            for product in raw_products:
                product_id, name, category, price, stock, expiry = product
                item_value = float(price) * stock
                if item_value > 1000:
                    high_value_items.append((name, item_value, stock))

            high_value_items.sort(key=lambda x: x[1], reverse=True)

            # Calculate metrics
            total_value = analytics['inventory_value']
            avg_item_value = total_value / len(raw_products) if raw_products else 0

            # Build detailed report
            details = "💰 INVENTORY VALUE ANALYSIS\n"
            details += "═" * 50 + "\n\n"

            details += "📦 Overall Inventory:\n"
            details += f"• Total Value: ₱ {total_value:,.2f}\n"
            details += f"• Total Items: {len(raw_products)}\n"
            details += f"• Average Item Value: ₱ {avg_item_value:,.2f}\n"
            details += f"• Active Categories: {analytics['active_categories']}\n\n"

            details += "📊 Value by Category:\n"
            for category, data in sorted(category_totals.items(), key=lambda x: x[1]['value'], reverse=True):
                percentage = (data['value'] / total_value * 100) if total_value > 0 else 0
                details += f"• {category}: ₱ {data['value']:,.2f} ({percentage:.1f}%)\n"
                details += f"  {data['items']} items | {data['stock']} total units\n"

            if high_value_items:
                details += "\n🏆 High-Value Items (>₱1,000):\n"
                for name, value, stock in high_value_items[:5]:
                    details += f"• {name}\n"
                    details += f"  Value: ₱ {value:,.2f} | Stock: {stock} units\n"

            QMessageBox.information(self.main_window, "Inventory Value Analysis", details)

        except Exception as e:
            print(f"Error showing inventory details: {e}")

    # ==================================================
    # REPORTS
    # ==================================================

    def update_reports(self):
        """Update reports page - COMPLETELY FIXED VERSION"""
        try:
            print("\n" + "=" * 60)
            print("UPDATING REPORTS PAGE")
            print("=" * 60)

            # Get current date range
            today = datetime.datetime.now()
            start_of_month = today.replace(day=1).date()
            end_of_month = today.date()

            print(f"Date range: {start_of_month} to {end_of_month}")

            # Get sales data
            monthly_sales_data = self.report_service.get_monthly_sales(start_of_month, end_of_month)
            total_monthly = sum(sale.total_amount for sale in monthly_sales_data)

            print(f"Monthly sales: ₱{total_monthly:,.2f} from {len(monthly_sales_data)} transactions")

            # Get top products with detailed info
            top_products_raw = self.repository.get_raw_top_selling_products(
                limit=5,
                start_date=start_of_month,
                end_date=end_of_month
            )

            print(f"Raw top products from DB: {top_products_raw}")

            # Format top products data
            top_products = []
            for product in top_products_raw:
                if len(product) >= 3:
                    name = product[0]
                    qty_sold = int(product[1])
                    revenue = float(product[2])

                    top_products.append({
                        'name': name,
                        'quantity_sold': qty_sold,
                        'revenue': revenue
                    })
                    print(f"  - {name}: {qty_sold} sold, ₱{revenue:,.2f}")

            # Get category sales
            category_sales_raw = self.repository.get_raw_sales_by_category(start_of_month, end_of_month)
            print(f"Raw category sales from DB: {category_sales_raw}")

            category_sales = {}
            for cat in category_sales_raw:
                if len(cat) >= 4:
                    category_name = cat[0] if cat[0] else "Uncategorized"
                    items_sold = int(cat[2]) if cat[2] else 0
                    revenue = float(cat[3]) if cat[3] else 0.0

                    category_sales[category_name] = {
                        'items_sold': items_sold,
                        'revenue': revenue
                    }
                    print(f"  - {category_name}: {items_sold} items, ₱{revenue:,.2f}")

            # Prepare complete analytics data
            analytics_data = {
                'monthly_sales': total_monthly,
                'top_products': top_products,
                'category_data': category_sales,
                'transaction_count': len(monthly_sales_data)
            }

            print(f"\nCalling update_financial_summary...")
            print(f"  Monthly sales: ₱{total_monthly:,.2f}")
            print(f"  Top products: {len(top_products)} items")
            print(f"  Categories: {len(category_sales)} categories")

            # Update the reports page
            self.main_window.page_rep.update_financial_summary(total_monthly, analytics_data)

            # Also update the bar chart directly with top products
            if top_products:
                chart_data = [(p['name'], p['revenue']) for p in top_products]
                print(f"\nUpdating bar chart with: {chart_data}")
                self.main_window.page_rep.update_bar_graph_with_prices(chart_data)

            # Update the table with product details
            if top_products:
                # Get current stock for each product
                table_data = []
                for product in top_products:
                    # Find product in inventory to get current stock
                    matching_product = next(
                        (p for p in self.products if p.name == product['name']),
                        None
                    )

                    if matching_product:
                        if matching_product.stock == 0:
                            status = "Out of Stock"
                        elif matching_product.stock <= 5:
                            status = "Low Stock"
                        else:
                            status = "In Stock"

                        price_str = f"₱ {matching_product.price:,.2f}"
                    else:
                        status = "Unknown"
                        price_str = "₱ 0.00"

                    table_data.append([
                        product['name'],
                        status,
                        price_str,
                        str(product['quantity_sold'])
                    ])

                print(f"\nUpdating table with {len(table_data)} rows...")
                self.main_window.page_rep.update_table_data(table_data)

            # Force GUI update
            print("\nForcing GUI refresh...")
            self.main_window.page_rep.update()
            self.main_window.page_rep.repaint()
            QApplication.processEvents()

            print("=" * 60)
            print("✓ REPORTS UPDATE COMPLETE")
            print("=" * 60 + "\n")

        except Exception as e:
            print(f"\n✗ ERROR UPDATING REPORTS:")
            print(f"Error type: {type(e).__name__}")
            print(f"Error message: {e}")
            import traceback
            traceback.print_exc()

    # ==================================================
    # TRANSACTION HISTORY
    # ==================================================

    def show_cashier_history(self):
        """Show today's transaction history for cashier with print/export"""
        try:
            today = datetime.datetime.now().date()
            transactions = self.report_service.get_daily_sales(today)

            # Format for display
            formatted_transactions = []
            total_amount = 0.0

            for transaction in transactions:
                # Handle time display
                if hasattr(transaction, 'sale_time') and transaction.sale_time:
                    if isinstance(transaction.sale_time, str):
                        time_str = transaction.sale_time[11:19] if len(transaction.sale_time) > 10 else "--:--"
                    else:
                        time_str = transaction.sale_time.strftime("%H:%M:%S")
                else:
                    time_str = "--:--"

                amount_str = f"₱ {transaction.total_amount:,.2f}"

                items_summary = transaction.items_summary
                if len(items_summary) > 50:
                    items_summary = items_summary[:50] + "..."

                formatted_transactions.append({
                    'time': time_str,
                    'transaction_id': transaction.transaction_id,
                    'items': items_summary,
                    'amount': amount_str
                })

                total_amount += transaction.total_amount

            # Get cashier name
            cashier_name = self.current_user.username if self.current_user else "Cashier"

            # Show dialog with cashier name
            dialog = TransactionHistoryDialog(self.main_window)
            dialog.update_data(formatted_transactions, total_amount, cashier_name)
            dialog.exec()

        except Exception as e:
            print(f"Error showing transaction history: {e}")
            import traceback
            traceback.print_exc()
    # ==================================================
    # SIGNAL CONNECTIONS
    # ==================================================

    def setup_connections(self):
        """Setup all signal connections"""
        # POS connections
        self.main_window.page_pos.btn_checkout.clicked.connect(self.handle_checkout)
        self.main_window.page_pos.btn_clear.clicked.connect(self.clear_cart)
        self.main_window.page_pos.btn_food.clicked.connect(lambda: self.render_pos_items("Food"))
        self.main_window.page_pos.btn_essentials.clicked.connect(lambda: self.render_pos_items("Essentials"))
        self.main_window.page_pos.btn_beverages.clicked.connect(lambda: self.render_pos_items("Beverages"))
        self.main_window.page_pos.search_input.textChanged.connect(self.handle_search)
        self.main_window.page_pos.input_cash.textChanged.connect(self.recalculate_totals)
        self.main_window.page_pos.btn_plus.clicked.connect(lambda: self.change_cart_quantity(1))
        self.main_window.page_pos.btn_minus.clicked.connect(lambda: self.change_cart_quantity(-1))
        self.main_window.page_pos.show_history_requested.connect(self.show_cashier_history)

        # Inventory connections
        self.main_window.page_inv.item_add_requested.connect(self.add_product)
        self.main_window.page_inv.item_edit_requested.connect(self.update_product)
        self.main_window.page_inv.item_delete_requested.connect(self.delete_product)
        self.main_window.page_inv.refresh_requested.connect(self.load_products)

        # Dashboard connections
        self.main_window.page_dash.sales_card_clicked.connect(self.show_sales_details)
        self.main_window.page_dash.stock_card_clicked.connect(self.show_low_stock_details)
        self.main_window.page_dash.inventory_card_clicked.connect(self.show_inventory_value_details)
        self.main_window.btn_dash.clicked.connect(self.update_dashboard_stats)

        # Reports connections
        self.main_window.btn_rep.clicked.connect(self.update_reports)

        # Logout connection
        self.main_window.btn_logout.clicked.connect(self.handle_logout)

    def _safe_update_dashboard(self):
        """Safely update dashboard with error handling"""
        try:
            if self.main_window and self.current_user and self.current_user.role == "Owner":
                print("\n--- Starting Dashboard Update ---")
                self.update_dashboard_stats()
                print("--- Dashboard Update Complete ---\n")
        except Exception as e:
            print(f"✗ Error updating dashboard: {e}")
            import traceback
            traceback.print_exc()
            # Don't crash - just show a warning
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(
                self.main_window,
                "Dashboard Update Error",
                f"Could not update dashboard: {str(e)}\n\nYou can continue using the system."
            )


    def _safe_update_reports(self):
        """Safely update reports with error handling"""
        try:
            if self.main_window and self.current_user and self.current_user.role == "Owner":
                print("\n--- Starting Reports Update ---")
                self.update_reports()
                print("--- Reports Update Complete ---\n")
        except Exception as e:
            print(f"✗ Error updating reports: {e}")
            import traceback
            traceback.print_exc()
            # Don't crash - just show a warning
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(
                self.main_window,
                "Reports Update Error",
                f"Could not update reports: {str(e)}\n\nYou can continue using the system."
            )



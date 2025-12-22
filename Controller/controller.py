"""
Controller for CartiMart POS System
 controller file that connects everything together.
Handles login, product management, sales, and reports.
"""

import sys
import datetime
import os
from PyQt6.QtWidgets import QApplication, QTableWidgetItem, QMessageBox
from PyQt6.QtGui import QPixmap

# Import all our model classes (the data objects)
from Model.product import Product
from Model.sale import Sale
from Model.user import User

# Import service classes (they do the business logic)
from services.product_service import ProductService
from services.sale_service import SaleService
from services.user_service import UserService
from services.report_service import ReportService

# Import the UI windows/screens
from View.view_login import LoginView
from View.view_system import MainSystemView, TransactionHistoryDialog

# Import database stuff
from repositories.database_repository import DatabaseRepository


class ProductImageManager:
    """Handles product pictures - where to find them and load them"""

    def __init__(self):
        # Folder where product images are stored
        self.image_dir = "product_images"
        # Create folder if it doesn't exist
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)

    def get_product_image_path(self, product_id, product_name):
        """Try to find an image for a product"""
        # List of possible image file names to try
        possible_paths = [
            os.path.join(self.image_dir, f"{product_id}.png"),
            os.path.join(self.image_dir, f"{product_id}.jpg"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.png"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.jpg"),
        ]

        # Check each possible path
        for path in possible_paths:
            if os.path.exists(path):
                return path  # Found it!
        return None  # No image found


class AppController:
    """Main controller class - this is like the brain of the application"""

    def __init__(self):
        """Setup everything when the app starts"""
        try:
            # Setup database connection
            self.repository = DatabaseRepository()

            # Create service objects (they handle business logic)
            self.product_service = ProductService(self.repository)
            self.sale_service = SaleService(self.repository)
            self.user_service = UserService(self.repository)
            self.report_service = ReportService(self.repository)
            self.image_manager = ProductImageManager()

            # Show login screen first
            self.login_view = LoginView()

            # Store current app state
            self.current_user = None       # Who's logged in
            self.current_sale = None       # Current shopping cart
            self.products = []             # List of all products
            self.main_window = None        # The main window (not shown yet)

            # Connect login button to login function
            self.login_view.login_btn.clicked.connect(self.handle_login)
            self.login_view.show()

        except Exception as e:
            # If anything goes wrong at startup, show error and quit
            QMessageBox.critical(None, "Startup Error", f"Cannot start application: {str(e)}")
            sys.exit(1)

    # ==================================================
    # Login/Logout Stuff
    # ==================================================

    def handle_login(self):
        """When user clicks login button"""
        username = self.login_view.user_input.text()
        password = self.login_view.pass_input.text()

        try:
            # Ask user service to check if login is correct
            user = self.user_service.authenticate_user(username, password)

            if not user:
                # Wrong username/password
                self.login_view.show_error("Invalid username or password")
                return

            # Login successful! Save user and open main system
            self.current_user = user
            self.open_main_system()

        except ValueError as e:
            # Something went wrong with login
            self.login_view.show_error(str(e))

    def handle_logout(self):
        """When user wants to logout"""
        try:
            if not self.current_user:
                return  # No one is logged in

            username = self.current_user.username

            # Ask user to confirm logout
            reply = QMessageBox.question(
                self.main_window,
                "Confirm Logout",
                f"Are you sure you want to logout?\n\nUser: {username}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Clear everything and go back to login
                self.clear_session_state()
                self.main_window.close()
                self.show_login_screen()

        except Exception as e:
            QMessageBox.warning(None, "Logout Error", f"An error occurred: {str(e)}")

    def clear_session_state(self):
        """Reset everything when user logs out"""
        self.current_user = None
        self.current_sale = None
        self.products = []

        # Also clear the POS screen
        if hasattr(self, 'main_window'):
            if hasattr(self.main_window, 'page_pos'):
                self.main_window.page_pos.cart_table.setRowCount(0)
                self.main_window.page_pos.input_cash.clear()
                self.main_window.page_pos.search_input.clear()
                self.main_window.page_pos.lbl_grand_total.setText("Total Sale: ₱ 0.00")
                self.main_window.page_pos.lbl_subtotal.setText("₱ 0.00")
                self.main_window.page_pos.lbl_change.setText("₱ 0.00")
                self.main_window.page_pos.lbl_cart.setText("Cart(0)")

    def show_login_screen(self):
        """Go back to login screen"""
        self.login_view = LoginView()
        self.login_view.login_btn.clicked.connect(self.handle_login)
        self.login_view.show()

    # ==================================================
    # Main System Window
    # ==================================================

    def open_main_system(self):
        """Open the main window after login"""
        # Close login window
        self.login_view.close()

        # Create main window
        self.main_window = MainSystemView()
        self.main_window.controller = self  # Let window know about controller

        # Load data and setup everything
        self.load_products()
        self.render_pos_items()
        self.setup_connections()
        self.setup_pos_category_buttons()
        self.setup_window_close_handler()

        # Show the window
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

        # Make sure UI updates properly
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        # Check user role and show appropriate buttons
        if self.current_user.role == "Cashier":
            # Cashiers only see POS, not dashboard or inventory
            self.main_window.btn_dash.hide()
            self.main_window.btn_inv.hide()
            self.main_window.btn_rep.hide()
            self.main_window.stack.setCurrentIndex(1)  # Go to POS page
        else:
            # Owners see everything
            self.main_window.stack.setCurrentIndex(0)  # Go to Dashboard
            self.main_window.btn_pos.hide()  # Owners don't need POS button

            # Update dashboard and reports after a small delay
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(100, self._safe_update_dashboard)
            QTimer.singleShot(300, self._safe_update_reports)

    def setup_pos_category_buttons(self):
        """Setup category buttons in POS (not much to do here)"""
        pass

    def setup_window_close_handler(self):
        """What to do when user tries to close the window"""
        self.main_window.closeEvent = self.handle_window_close

    def handle_window_close(self, event):
        """Ask user if they really want to quit"""
        reply = QMessageBox.question(
            self.main_window,
            "Exit System",
            "Are you sure you want to exit the application?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.clear_session_state()
            event.accept()  # Close the window
        else:
            event.ignore()  # Don't close

    # ==================================================
    # Product Management
    # ==================================================

    def load_products(self):
        """Load all products from database"""
        try:
            # Fix any products with negative stock (shouldn't happen)
            self.product_service.fix_negative_stock_in_database()

            # Get all products
            self.products = self.product_service.get_all_products()

            # Update inventory table
            self.refresh_inventory_table()
        except Exception as e:
            QMessageBox.warning(self.main_window, "Error", f"Failed to load products: {str(e)}")

    def add_product(self, product_data):
        """Add a new product"""
        try:
            # Create product using service
            product = self.product_service.create_product(
                name=product_data['name'],
                category=product_data['category'],
                price=product_data['price'],
                stock=product_data['stock'],
                expiry=product_data.get('expiry')
            )

            # Add to our list and update UI
            self.products.append(product)
            self.refresh_inventory_table()
            self.render_pos_items()

            QMessageBox.information(self.main_window, "Success", f"Product '{product.name}' added!")

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Error", str(e))
        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to add product: {str(e)}")

    def update_product(self, product_id, product_data):
        """Edit/update an existing product"""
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

            # Find and update in our list
            index = next((i for i, p in enumerate(self.products) if p.id == product_id), -1)
            if index >= 0:
                self.products[index] = updated_product

            # Update UI
            self.refresh_inventory_table()
            self.render_pos_items()

            QMessageBox.information(self.main_window, "Success", "Product updated!")

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Error", str(e))
        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to update product: {str(e)}")

    def delete_product(self, product_id):
        """Delete a product"""
        try:
            # Find the product
            product = next((p for p in self.products if p.id == product_id), None)
            if not product:
                QMessageBox.warning(self.main_window, "Error", "Product not found")
                return

            # Ask for confirmation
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
                    # Remove from list and update UI
                    self.products = [p for p in self.products if p.id != product_id]
                    self.refresh_inventory_table()
                    self.render_pos_items()
                    QMessageBox.information(self.main_window, "Success", "Product deleted!")
                else:
                    QMessageBox.warning(self.main_window, "Error", "Failed to delete product")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to delete product: {str(e)}")

    def refresh_inventory_table(self):
        """Update the inventory table in UI"""
        if not hasattr(self, 'main_window') or not hasattr(self, 'products'):
            return

        # Clear old data
        self.main_window.page_inv.clear_table()

        # Add each product as a row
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
    # Point of Sale (Checkout/Cashier)
    # ==================================================

    def render_pos_items(self, category_filter=None, search_text=""):
        """Show products in POS screen"""
        if not hasattr(self, 'products'):
            return

        # Clear old products
        self.main_window.page_pos.clear_grid()

        row = 0
        col = 0
        max_cols = 3
        item_count = 0

        # Show each product as a button
        for product in self.products:
            # Skip if out of stock
            if product.stock <= 0:
                continue

            # Skip if not in selected category
            if category_filter and product.category != category_filter:
                continue

            # Skip if search text doesn't match
            if search_text and search_text.lower() not in product.name.lower():
                continue

            # Try to get product image
            icon_path = self.image_manager.get_product_image_path(product.id, product.name)
            icon_pixmap = QPixmap(icon_path) if icon_path else None

            # Create product button
            card = self.main_window.page_pos.add_product_button(
                product.name,
                product.price,
                product.stock,
                row, col,
                icon_pixmap
            )

            # When clicked, add to cart
            card.clicked.connect(lambda checked=False, pid=product.id:
                               self.add_to_cart(pid, 1))

            # Move to next column/row
            col += 1
            if col >= max_cols:
                col = 0
                row += 1

            item_count += 1

        # Update count display
        self.main_window.page_pos.update_item_count(item_count)

    def add_to_cart(self, product_id, quantity=1):
        """Add product to shopping cart"""
        try:
            # Find the product
            product = next((p for p in self.products if p.id == product_id), None)
            if not product:
                QMessageBox.warning(self.main_window, "Error", "Product not found")
                return

            # Create new sale/cart if needed
            if not self.current_sale:
                self.current_sale = self.sale_service.create_sale(
                    cashier_id=self.current_user.id if self.current_user else None
                )

            # Add item to sale
            self.current_sale.add_item(product, quantity)

            # Update UI
            self.update_cart_display()
            self.recalculate_totals()

        except ValueError as e:
            QMessageBox.warning(self.main_window, "Cannot Add Item", str(e))

    def update_cart_display(self):
        """Update the cart table in UI"""
        table = self.main_window.page_pos.cart_table
        table.setRowCount(0)  # Clear table

        if not self.current_sale:
            return  # No sale/cart

        # Add each item as a row
        for item in self.current_sale.items:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(item.product.name))
            table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            table.setItem(row, 2, QTableWidgetItem(f"{item.subtotal:.2f}"))
            table.setItem(row, 3, QTableWidgetItem(f"{item.unit_price:.2f}"))
            table.setItem(row, 4, QTableWidgetItem(str(item.product.id)))

        # Update cart header with item count
        item_count = self.current_sale.get_item_count() if self.current_sale else 0
        self.main_window.page_pos.update_cart_header(item_count)

    def change_cart_quantity(self, delta):
        """Increase or decrease quantity of item in cart"""
        if not self.current_sale:
            return

        table = self.main_window.page_pos.cart_table
        current_row = table.currentRow()

        if current_row < 0:
            return  # No row selected

        # Get product ID from selected row
        product_id = int(table.item(current_row, 4).text())

        try:
            # Get current quantity
            current_qty = int(table.item(current_row, 1).text())
            new_qty = current_qty + delta  # Add or subtract

            # Update or remove item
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
        """Empty the shopping cart"""
        self.current_sale = None
        self.main_window.page_pos.cart_table.setRowCount(0)
        self.recalculate_totals()

    def handle_checkout(self):
        """Process payment and complete sale"""
        try:
            # Check if cart has items
            if not self.current_sale or self.current_sale.is_empty():
                QMessageBox.warning(self.main_window, "Cart Empty", "No items to checkout!")
                return

            # Get cash amount from input
            try:
                cash_text = self.main_window.page_pos.input_cash.text()
                cash_given = float(cash_text)
            except ValueError:
                QMessageBox.warning(self.main_window, "Invalid Cash", "Please enter a valid amount.")
                return

            # Process payment
            try:
                change = self.current_sale.process_payment(cash_given)
            except ValueError as e:
                QMessageBox.warning(self.main_window, "Checkout Error", str(e))
                return

            # Update stock for each item
            for item in self.current_sale.items:
                try:
                    self.product_service.update_product_stock(
                        item.product.id,
                        -item.quantity  # Subtract from stock
                    )
                except ValueError as e:
                    QMessageBox.warning(self.main_window, "Stock Error", str(e))
                    return
                except Exception as e:
                    QMessageBox.warning(self.main_window, "Stock Error", f"Failed to update stock: {str(e)}")
                    return

            # Save sale to database
            sale_id = self.sale_service.process_sale(self.current_sale)

            if sale_id:
                # Show success message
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
                self.load_products()
                self.render_pos_items()

                # Update dashboard and reports if owner
                if self.current_user and self.current_user.role == "Owner":
                    self.update_dashboard_stats()
                    self.update_reports()

        except Exception as e:
            QMessageBox.critical(self.main_window, "System Error",
                               f"Unexpected error during checkout: {str(e)}")

    def recalculate_totals(self):
        """Update all the total/cash/change amounts"""
        if not self.current_sale:
            total = 0.0
            item_count = 0
        else:
            total = self.current_sale.total
            item_count = self.current_sale.get_item_count()

        # Update total displays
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
        """Filter products by search text"""
        self.render_pos_items(category_filter=None, search_text=text)

    # ==================================================
    # Dashboard (Owner only)
    # ==================================================

    def update_dashboard_stats(self):
        """Update dashboard with current stats"""
        try:
            today = datetime.datetime.now().date()

            # Get data from database
            raw_today_sales = self.repository.get_raw_sales_by_date(today)
            raw_recent_days = self.repository.get_raw_daily_sales_summary(days=4)
            raw_low_stock = self.repository.get_raw_products_by_stock_level(max_stock=5)
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_recent_sales = self.repository.get_sales_by_date_range(today, today)

            # Calculate today's sales
            today_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0

            # Calculate 3-day average (excluding today)
            avg_recent_sales = 0.0
            if len(raw_recent_days) > 1:
                recent_sales_excluding_today = [float(day[2]) for day in raw_recent_days[1:]]
                avg_recent_sales = sum(recent_sales_excluding_today) / len(
                    recent_sales_excluding_today) if recent_sales_excluding_today else 0

            # Calculate sales change percentage
            sales_change = 0
            if avg_recent_sales > 0:
                sales_change = ((today_sales - avg_recent_sales) / avg_recent_sales) * 100

            # Decide color and text for sales card
            change_symbol = "↑" if sales_change >= 0 else "↓"
            change_color = "#10B981" if sales_change >= 0 else "#EF4444"

            if avg_recent_sales > 0:
                subtitle_text = f"{change_symbol} {abs(sales_change):.1f}% vs 3-day avg"
            else:
                subtitle_text = "First sale today!"

            # Count low stock items
            critical_items = []  # Stock = 0
            warning_items = []   # Stock 1-5

            for product in raw_low_stock:
                stock = product[4]
                if stock == 0:
                    critical_items.append(product)
                elif stock <= 5:
                    warning_items.append(product)

            low_stock_count = len(warning_items)
            out_of_stock_count = len(critical_items)
            total_alerts = low_stock_count + out_of_stock_count

            # Decide color and text for stock card
            if total_alerts == 0:
                alert_subtitle = "All items in stock ✓"
                alert_color = "#10B981"
            elif out_of_stock_count > 0:
                alert_subtitle = f"🔴 {out_of_stock_count} out, {low_stock_count} low"
                alert_color = "#EF4444"
            else:
                alert_subtitle = f"⚠️ {low_stock_count} items need restocking"
                alert_color = "#F59E0B"

            # Calculate inventory value
            inventory_value = sum(
                float(category[3]) for category in raw_inventory_value
            ) if raw_inventory_value else 0.0

            # Count categories with stock
            active_categories = len([cat for cat in raw_inventory_value if cat[1] > 0])

            inventory_subtitle = f"{active_categories} categories" if active_categories > 0 else "No stock"
            transaction_count = len(raw_recent_sales)

            # Update dashboard cards
            self.main_window.page_dash.card_sales.update_data(
                f"₱ {today_sales:,.2f}",
                subtitle_text,
                change_color
            )

            self.main_window.page_dash.card_stock.update_data(
                str(total_alerts),
                alert_subtitle,
                alert_color
            )

            self.main_window.page_dash.card_inventory_value.update_data(
                f"₱ {inventory_value:,.2f}",
                inventory_subtitle,
                "#3B82F6"
            )

            # Update transaction table
            self.update_recent_transactions_table(raw_recent_sales)

            # Save data for popup details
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

        except Exception as e:
            QMessageBox.warning(self.main_window, "Error", f"Failed to update dashboard: {str(e)}")

    def update_recent_transactions_table(self, transactions):
        """Show recent transactions in dashboard table"""
        table = self.main_window.page_dash.dash_table
        table.setRowCount(0)  # Clear table

        if not transactions:
            return  # No transactions

        # Show only last 5 transactions
        for i, transaction in enumerate(transactions[:5]):
            try:
                if len(transaction) < 8:
                    continue  # Skip if data is incomplete

                # Extract data from tuple
                sale_id = transaction[0]
                transaction_id = transaction[1]
                total_amount = float(transaction[2])
                sale_time = transaction[3]
                cash_received = transaction[4]
                change_amount = transaction[5]
                username = transaction[6]
                items_summary = transaction[7] if transaction[7] else "No items"

                # Format time (get just the time part)
                if isinstance(sale_time, str):
                    time_str = sale_time[11:19] if len(sale_time) > 10 else sale_time[:8]
                elif hasattr(sale_time, 'strftime'):
                    time_str = sale_time.strftime("%H:%M:%S")
                else:
                    time_str = "--:--:--"

                # Shorten long item lists
                if items_summary and len(items_summary) > 50:
                    items_display = items_summary[:50] + "..."
                else:
                    items_display = items_summary if items_summary else "No items"

                # Add row to table
                row = table.rowCount()
                table.insertRow(row)
                table.setItem(row, 0, QTableWidgetItem(time_str))
                table.setItem(row, 1, QTableWidgetItem(str(transaction_id)))
                table.setItem(row, 2, QTableWidgetItem(items_display))
                table.setItem(row, 3, QTableWidgetItem(f"₱ {total_amount:.2f}"))

            except Exception:
                continue  # Skip if there's an error with this transaction

    def show_sales_details(self):
        """Show popup with detailed sales info"""
        try:
            # Make sure dashboard data is loaded
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            if not hasattr(self, 'dashboard_analytics'):
                QMessageBox.warning(
                    self.main_window,
                    "Data Not Available",
                    "Please wait for dashboard to load."
                )
                return

            analytics = self.dashboard_analytics
            today = datetime.datetime.now().date()
            yesterday = today - datetime.timedelta(days=1)

            # Get more sales data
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

            # Calculate average transaction amount
            avg_transaction = analytics['today_sales'] / analytics['transaction_count'] if analytics[
                                                                                               'transaction_count'] > 0 else 0

            # Build details text
            details = "📊 Sales Analytics\n"
            details += "═" * 50 + "\n\n"

            details += "📈 Sales Performance:\n"
            details += f"• Today: ₱ {analytics['today_sales']:,.2f}\n"
            details += f"• Yesterday: ₱ {yesterday_sales:,.2f}\n"
            details += f"• This Week: ₱ {weekly_sales:,.2f}\n"
            details += f"• This Month: ₱ {monthly_sales:,.2f}\n\n"

            details += "📊 Transaction Metrics:\n"
            details += f"• Total Transactions: {analytics['transaction_count']}\n"
            details += f"• Average Transaction: ₱ {avg_transaction:,.2f}\n"

            # Add percentage changes if available
            if yesterday_sales > 0:
                daily_change = ((analytics['today_sales'] - yesterday_sales) / yesterday_sales) * 100
                details += f"• Daily Change: {daily_change:+.1f}%\n"

            if analytics['avg_recent_sales'] > 0:
                details += f"• vs 3-Day Avg: {analytics['sales_change']:+.1f}%\n"

            QMessageBox.information(self.main_window, "Sales Analytics", details)

        except Exception:
            QMessageBox.warning(self.main_window, "Error", "Unable to load sales details.")

    def show_low_stock_details(self):
        """Show popup with low stock items"""
        try:
            # Make sure data is loaded
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics
            critical_items = analytics['critical_items']  # Out of stock
            warning_items = analytics['warning_items']    # Low stock

            # Build details text
            details = "⚠️ Stock Alert Details\n"
            details += "═" * 50 + "\n\n"

            if critical_items:
                details += "🔴 Out of Stock:\n"
                for product in critical_items[:10]:  # Show first 10
                    product_id, name, category, price, stock, expiry = product
                    details += f"• {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Last Price: ₱ {float(price):,.2f}\n\n"

            if warning_items:
                details += "🟡 Low Stock:\n"
                for product in warning_items[:10]:  # Show first 10
                    product_id, name, category, price, stock, expiry = product

                    # Different urgency indicators
                    if stock <= 2:
                        urgency = "🔴"  # Very low
                    elif stock <= 3:
                        urgency = "🟠"  # Low
                    else:
                        urgency = "🟡"  # Getting low

                    details += f"{urgency} {name}\n"
                    details += f"  Category: {category}\n"
                    details += f"  Current Stock: {stock} units\n\n"

            # Add summary
            total_alerts = len(critical_items) + len(warning_items)
            details += "📋 Summary:\n"
            details += f"• Total Alerts: {total_alerts} items\n"
            details += f"• Out of Stock: {len(critical_items)} items\n"
            details += f"• Low Stock (1-5): {len(warning_items)} items\n"

            # Show as warning if there are critical items
            if critical_items:
                QMessageBox.warning(self.main_window, "Stock Alerts", details)
            else:
                QMessageBox.information(self.main_window, "Stock Alerts", details)

        except Exception:
            pass  # Don't show error for stock details

    def show_inventory_value_details(self):
        """Show popup with inventory value breakdown"""
        try:
            # Make sure data is loaded
            if not hasattr(self, 'dashboard_analytics'):
                self.update_dashboard_stats()

            analytics = self.dashboard_analytics
            raw_inventory_value = self.repository.get_raw_inventory_value()
            raw_products = self.repository.get_all_products()

            # Group by category
            category_totals = {}
            for category, item_count, total_stock, category_value in raw_inventory_value:
                category_totals[category] = {
                    'value': float(category_value),
                    'items': item_count,
                    'stock': total_stock
                }

            # Find high-value items (>₱1000)
            high_value_items = []
            for product in raw_products:
                product_id, name, category, price, stock, expiry = product
                item_value = float(price) * stock
                if item_value > 1000:
                    high_value_items.append((name, item_value, stock))

            # Sort by value (highest first)
            high_value_items.sort(key=lambda x: x[1], reverse=True)

            total_value = analytics['inventory_value']
            avg_item_value = total_value / len(raw_products) if raw_products else 0

            # Build details text
            details = "💰 Inventory Value Analysis\n"
            details += "═" * 50 + "\n\n"

            details += "📦 Overall Inventory:\n"
            details += f"• Total Value: ₱ {total_value:,.2f}\n"
            details += f"• Total Items: {len(raw_products)}\n"
            details += f"• Average Item Value: ₱ {avg_item_value:,.2f}\n\n"

            details += "📊 Value by Category:\n"
            # Show categories sorted by value
            for category, data in sorted(category_totals.items(), key=lambda x: x[1]['value'], reverse=True):
                percentage = (data['value'] / total_value * 100) if total_value > 0 else 0
                details += f"• {category}: ₱ {data['value']:,.2f} ({percentage:.1f}%)\n"

            # Show high-value items
            if high_value_items:
                details += "\n🏆 High-Value Items (>₱1,000):\n"
                for name, value, stock in high_value_items[:5]:  # Show top 5
                    details += f"• {name}\n"
                    details += f"  Value: ₱ {value:,.2f}\n"

            QMessageBox.information(self.main_window, "Inventory Analysis", details)

        except Exception:
            pass  # Don't show error for inventory details

    # ==================================================
    # Reports (Owner only)
    # ==================================================

    def update_reports(self):
        """Update reports page with data"""
        try:
            today = datetime.datetime.now()
            start_of_month = today.replace(day=1).date()
            end_of_month = today.date()

            # Get monthly sales
            monthly_sales_data = self.report_service.get_monthly_sales(start_of_month, end_of_month)
            total_monthly = sum(sale.total_amount for sale in monthly_sales_data)

            # Get top selling products
            top_products_raw = self.repository.get_raw_top_selling_products(
                limit=5,
                start_date=start_of_month,
                end_date=end_of_month
            )

            # Format top products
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

            # Get sales by category
            category_sales_raw = self.repository.get_raw_sales_by_category(start_of_month, end_of_month)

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

            # Prepare data for reports page
            analytics_data = {
                'monthly_sales': total_monthly,
                'top_products': top_products,
                'category_data': category_sales,
                'transaction_count': len(monthly_sales_data)
            }

            # Update reports page
            self.main_window.page_rep.update_financial_summary(total_monthly, analytics_data)

            # Update bar chart with top products
            if top_products:
                chart_data = [(p['name'], p['revenue']) for p in top_products]
                self.main_window.page_rep.update_bar_graph_with_prices(chart_data)

            # Update product table
            if top_products:
                table_data = []
                for product in top_products:
                    # Find product in our list to get current stock
                    matching_product = next(
                        (p for p in self.products if p.name == product['name']),
                        None
                    )

                    # Determine stock status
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

                    # Add to table data
                    table_data.append([
                        product['name'],
                        status,
                        price_str,
                        str(product['quantity_sold'])
                    ])

                # Update table in UI
                self.main_window.page_rep.update_table_data(table_data)

            # Force UI to refresh
            self.main_window.page_rep.update()
            self.main_window.page_rep.repaint()
            QApplication.processEvents()

        except Exception:
            pass  # Don't show error for reports

    # ==================================================
    # Transaction History (Cashier)
    # ==================================================

    def show_cashier_history(self):
        """Show today's transactions for cashier"""
        try:
            today = datetime.datetime.now().date()
            transactions = self.report_service.get_daily_sales(today)

            formatted_transactions = []
            total_amount = 0.0

            # Format each transaction for display
            for transaction in transactions:
                # Get time (handle different formats)
                if hasattr(transaction, 'sale_time') and transaction.sale_time:
                    if isinstance(transaction.sale_time, str):
                        time_str = transaction.sale_time[11:19] if len(transaction.sale_time) > 10 else "--:--"
                    else:
                        time_str = transaction.sale_time.strftime("%H:%M:%S")
                else:
                    time_str = "--:--"

                amount_str = f"₱ {transaction.total_amount:,.2f}"

                # Shorten long item lists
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

            # Show history dialog
            dialog = TransactionHistoryDialog(self.main_window)
            dialog.update_data(formatted_transactions, total_amount, cashier_name)
            dialog.exec()

        except Exception:
            pass  # Don't show error for history

    # ==================================================
    # Connect Everything Together
    # ==================================================

    def setup_connections(self):
        """Connect buttons to their functions"""
        # POS screen connections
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

        # Inventory screen connections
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

        # Logout button
        self.main_window.btn_logout.clicked.connect(self.handle_logout)

    def _safe_update_dashboard(self):
        """Update dashboard without crashing if something goes wrong"""
        try:
            if self.main_window and self.current_user and self.current_user.role == "Owner":
                self.update_dashboard_stats()
        except Exception:
            pass  # Just skip it if there's an error

    def _safe_update_reports(self):
        """Update reports without crashing if something goes wrong"""
        try:
            if self.main_window and self.current_user and self.current_user.role == "Owner":
                self.update_reports()
        except Exception:
            pass  # Just skip it if there's an error
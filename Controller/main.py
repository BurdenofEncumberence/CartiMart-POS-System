import sys
import random
import datetime
import os
from PyQt6.QtWidgets import QApplication, QTableWidgetItem, QMessageBox
from PyQt6.QtGui import QPixmap

from Model.model import TodoModel
from View.view_login import LoginView
from View.view_system import MainSystemView, TransactionHistoryDialog


class ProductImageManager:
    """Manages product images/icons"""

    def __init__(self):
        self.image_dir = "product_images"

        # Create directory if it doesn't exist
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)

    def get_product_image(self, product_id, product_name, category):
        """Get image path for a product"""
        # First check for specific product image
        image_paths = [
            os.path.join(self.image_dir, f"{product_id}.png"),
            os.path.join(self.image_dir, f"{product_id}.jpg"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.png"),
            os.path.join(self.image_dir, f"{product_name.replace(' ', '_').lower()}.jpg"),
        ]

        for path in image_paths:
            if os.path.exists(path):
                return path

        # Return None if no image found (will use placeholder)
        return None

    def set_product_image(self, product_id, image_path):
        """Set image for a product"""
        if not os.path.exists(image_path):
            return False

        # Copy image to product_images folder
        import shutil
        dest_path = os.path.join(self.image_dir, f"{product_id}.png")
        try:
            shutil.copy2(image_path, dest_path)
            return True
        except:
            return False

    def get_category_image(self, category):
        """Get default emoji for a category"""
        category_lower = category.lower()
        default_images = {
            "food": "🍔",
            "beverages": "🥤",
            "essentials": "🧴",
            "other": "🛒"
        }

        for key, emoji in default_images.items():
            if key in category_lower:
                return emoji
        return default_images["other"]


class AppController:
    def __init__(self):
        try:
            self.model = TodoModel()
            self.login_view = LoginView()
            self.current_role = None
            self.authenticated_user = None
            self.image_manager = ProductImageManager()  # ADDED: Image manager

            # Connect Login
            self.login_view.login_btn.clicked.connect(self.handle_login)
            self.login_view.show()

        except Exception as e:
            print(f"Error initializing application: {e}")
            QMessageBox.critical(None, "Startup Error",
                                 f"Cannot connect to database.\n\nError: {str(e)}")
            sys.exit(1)

    # ==================================================
    # AUTHENTICATION BUSINESS LOGIC
    # ==================================================
    def handle_login(self):
        """Business logic for login"""
        username = self.login_view.user_input.text()
        password = self.login_view.pass_input.text()

        # Business validation
        if not username or not password:
            self.login_view.show_error("Please fill all fields")
            return

        # Use model for database operation
        user_data = self.model.get_user_by_credentials(username, password)

        # Business logic processing
        if not user_data:
            self.login_view.show_error("Invalid username or password")
            return

        # Format user data for application use
        self.authenticated_user = {
            'id': user_data[0],
            'username': user_data[1],
            'role': user_data[2]
        }
        self.current_role = user_data[2]

        # Business decision based on role
        self.login_view.show_success(f"Login Successful!\nLogged in as {user_data[2]}")
        self.open_system_for_role(user_data[2])

    def open_system_for_role(self, role):
        """Open system with role-specific restrictions"""
        self.login_view.close()
        self.main_window = MainSystemView()

        self.main_window.controller = self
        # Load data from database
        self.load_inventory_from_db()

        # Apply role-based restrictions
        if role == "Cashier":  # Note: Database uses "Cashier" not "User"
            self.main_window.btn_dash.hide()
            self.main_window.btn_inv.hide()
            self.main_window.btn_rep.hide()
            self.main_window.stack.setCurrentIndex(1)  # Start at POS

        else:  # Owner
            self.main_window.stack.setCurrentIndex(0)  # Start at Dashboard

            self.update_dashboard_stats()
            self.main_window.btn_pos.hide()

        # Render POS items from database
        self.render_pos_items()

        # Connect POS actions
        self.main_window.page_pos.btn_checkout.clicked.connect(self.handle_checkout)
        self.main_window.page_pos.btn_clear.clicked.connect(self.clear_cart)
        self.main_window.page_pos.btn_food.clicked.connect(lambda: self.render_pos_items("Food"))
        self.main_window.page_pos.btn_essentials.clicked.connect(lambda: self.render_pos_items("Essentials"))
        self.main_window.page_pos.btn_beverages.clicked.connect(lambda: self.render_pos_items("Beverages"))
        self.main_window.page_pos.search_input.textChanged.connect(self.handle_search)
        self.main_window.page_pos.input_cash.textChanged.connect(lambda: self.recalculate_totals())
        self.main_window.page_pos.btn_plus.clicked.connect(lambda: self.change_qty(1))
        self.main_window.page_pos.btn_minus.clicked.connect(lambda: self.change_qty(-1))

        # Connect POS history button
        self.main_window.page_pos.show_history_requested.connect(self.show_cashier_history)

        # Connect Dashboard card click signals (Owner only)
        if role == "Owner":
            self.main_window.page_dash.sales_card_clicked.connect(self.show_sales_details)
            self.main_window.page_dash.stock_card_clicked.connect(self.show_low_stock_details)
            self.main_window.page_dash.inventory_card_clicked.connect(self.show_inventory_value_details)

            self.main_window.btn_dash.clicked.connect(self.update_dashboard_stats)
            self.main_window.btn_rep.clicked.connect(self.update_reports)

        # Connect Inventory actions
        self.main_window.page_inv.item_add_requested.connect(self.add_inv_item_db)
        self.main_window.page_inv.item_edit_requested.connect(self.edit_inv_item_db)
        self.main_window.page_inv.item_delete_requested.connect(self.delete_inv_item_db)
        self.main_window.page_inv.refresh_requested.connect(self.load_inventory_from_db)

        # NEW: Connect logout button (works for both Owner and Cashier)
        self.main_window.btn_logout.clicked.connect(self.handle_logout)

        # NEW: Setup window close handler
        self.setup_window_close_handler()

        self.main_window.show()

    # ==================================================
    # LOGOUT BUSINESS LOGIC
    # ==================================================
    def handle_logout(self):
        """Business logic for logout"""
        try:
            # Business decision: Confirm logout
            username = self.authenticated_user['username'] if self.authenticated_user else 'User'
            reply = QMessageBox.question(
                self.main_window,
                "Confirm Logout",
                f"Are you sure you want to logout?\n\nUser: {username}",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Business logic: Cleanup session data
                self.cleanup_session_data()

                # Business logic: Clear user data
                self.current_role = None
                self.authenticated_user = None

                # Business logic: Close main window
                self.main_window.close()

                # Business logic: Show login screen again
                self.login_view = LoginView()
                self.login_view.login_btn.clicked.connect(self.handle_login)
                self.login_view.show()

                # Business logic: Show confirmation message
                self.login_view.show_success(f"Goodbye, {username}! You have been logged out successfully.")

        except Exception as e:
            print(f"Business error during logout: {e}")
            QMessageBox.warning(None, "Logout Error", f"An error occurred during logout: {str(e)}")

    def cleanup_session_data(self):
        """Business logic: Cleanup session data"""
        try:
            # Clear cart data
            if hasattr(self, 'main_window') and hasattr(self.main_window, 'page_pos'):
                self.main_window.page_pos.cart_table.setRowCount(0)
                self.main_window.page_pos.input_cash.clear()
                self.main_window.page_pos.search_input.clear()
                self.main_window.page_pos.lbl_grand_total.setText("Total Sale: ₱ 0.00")
                self.main_window.page_pos.lbl_subtotal.setText("₱ 0.00")
                self.main_window.page_pos.lbl_change.setText("₱ 0.00")
                self.main_window.page_pos.lbl_cart.setText("Cart(0)")

            # Clear dashboard data
            if hasattr(self, 'main_window') and hasattr(self.main_window, 'page_dash'):
                self.main_window.page_dash.card_sales.update_data("₱ 0.00", "Today's Sales", "#E0F2FE")
                self.main_window.page_dash.card_stock.update_data("0", "Items Need Restocking", "#FFB6C1")
                self.main_window.page_dash.card_inventory_value.update_data("₱ 0.00", "Total Stock Value", "#E0F2FE")
                self.main_window.page_dash.dash_table.setRowCount(0)

            # Clear inventory data
            if hasattr(self, 'db_products'):
                del self.db_products

            # Clear reports data
            if hasattr(self, 'main_window') and hasattr(self.main_window, 'page_rep'):
                # Reset KPI cards
                if hasattr(self.main_window.page_rep, 'kpi_labels'):
                    for label in self.main_window.page_rep.kpi_labels.values():
                        label.setText("₱ 0.00")

                # Reset progress bars
                if hasattr(self.main_window.page_rep, 'daily_prog'):
                    self.main_window.page_rep.daily_prog.setValue(0)
                    self.main_window.page_rep.monthly_prog.setValue(0)
                    self.main_window.page_rep.yearly_prog.setValue(0)
                    self.main_window.page_rep.lbl_daily_pct.setText("0%")
                    self.main_window.page_rep.lbl_monthly_pct.setText("0%")
                    self.main_window.page_rep.lbl_yearly_pct.setText("0%")
                    self.main_window.page_rep.lbl_daily_value.setText("₱ 0.00")
                    self.main_window.page_rep.lbl_monthly_value.setText("₱ 0.00")
                    self.main_window.page_rep.lbl_yearly_value.setText("₱ 0.00")

                # Reset table
                if hasattr(self.main_window.page_rep, 'table'):
                    self.main_window.page_rep.table.setRowCount(0)

                # Reset goal status
                if hasattr(self.main_window.page_rep, 'lbl_goal_status'):
                    self.main_window.page_rep.lbl_goal_status.setText("On track to hit daily target")

                # Clear category performance widgets
                if hasattr(self.main_window.page_rep, 'category_layout'):
                    for i in reversed(range(self.main_window.page_rep.category_layout.count())):
                        widget = self.main_window.page_rep.category_layout.itemAt(i).widget()
                        if widget is not None:
                            widget.deleteLater()

        except Exception as e:
            print(f"Business error during cleanup: {e}")

    def setup_window_close_handler(self):
        """Setup handler for window close event"""
        self.main_window.closeEvent = self.handle_window_close

    def handle_window_close(self, event):
        """Business logic for window close"""
        # Business decision: Ask for confirmation on close
        reply = QMessageBox.question(
            self.main_window,
            "Exit System",
            "Are you sure you want to exit the application?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Business logic: Clear session data
            self.cleanup_session_data()
            self.current_role = None
            self.authenticated_user = None
            event.accept()
        else:
            event.ignore()

    # ==================================================
    # INVENTORY BUSINESS LOGIC
    # ==================================================
    def load_inventory_from_db(self):
        """Business logic for loading and formatting inventory"""
        try:
            raw_products = self.model.get_all_products()
            self.db_products = []

            for product in raw_products:
                product_id, name, category, price, stock, expiry = product

                # Business logic: Get product image
                icon_path = self.image_manager.get_product_image(product_id, name, category)
                icon_pixmap = QPixmap(icon_path) if icon_path else None

                self.db_products.append({
                    "id": product_id,
                    "name": name,
                    "category": category,
                    "price": float(price),
                    "stock": stock,
                    "expiry": expiry,
                    "icon": icon_pixmap  # Can be None for placeholder
                })

            # Update view
            self.refresh_inventory_table()

        except Exception as e:
            print(f"Business error loading inventory: {e}")
            QMessageBox.warning(self.main_window, "Error", f"Failed to load inventory: {str(e)}")

    def add_inv_item_db(self, data):
        """Business logic for adding inventory item"""
        try:
            # Business validation
            if not data['name'] or not data['category']:
                QMessageBox.warning(self.main_window, "Error", "Name and category are required!")
                return

            # Use model for database operation
            product_id = self.model.add_product(
                name=data['name'],
                category=data['category'],
                price=data['price'],
                stock=data['stock'],
                expiry=data['expiry']
            )

            # Business logic processing result
            if product_id:
                QMessageBox.information(self.main_window, "Success", f"Product '{data['name']}' added!")
                self.load_inventory_from_db()
                self.render_pos_items()
            else:
                QMessageBox.warning(self.main_window, "Error", "Failed to add product.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to add product: {str(e)}")

    def edit_inv_item_db(self, item_id, data):
        """Business logic for editing inventory item"""
        try:
            # Business validation
            if not data['name']:
                QMessageBox.warning(self.main_window, "Error", "Product name is required!")
                return

            # Use model for database operation
            success = self.model.update_product(
                product_id=item_id,
                name=data['name'],
                category=data['category'],
                price=data['price'],
                stock=data['stock'],
                expiry=data['expiry']
            )

            # Process result
            if success:
                QMessageBox.information(self.main_window, "Success", "Product updated!")
                self.load_inventory_from_db()
                self.render_pos_items()
            else:
                QMessageBox.warning(self.main_window, "Error", "Failed to update product.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to update product: {str(e)}")

    def delete_inv_item_db(self, item_id):
        """Business logic for deleting inventory item"""
        try:
            # Business decision: Confirm deletion
            reply = QMessageBox.question(
                self.main_window,
                "Confirm Delete",
                "Are you sure you want to delete this product?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Use model for database operation
                success = self.model.delete_product(item_id)

                # Process result
                if success:
                    QMessageBox.information(self.main_window, "Success", "Product deleted!")
                    self.load_inventory_from_db()
                    self.render_pos_items()
                else:
                    QMessageBox.warning(self.main_window, "Error", "Failed to delete product.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to delete product: {str(e)}")

    # ==================================================
    # POS BUSINESS LOGIC
    # ==================================================
    def render_pos_items(self, category_filter=None, search_text=""):
        """Business logic for rendering POS items"""
        if not hasattr(self, 'db_products'):
            self.load_inventory_from_db()

        self.main_window.page_pos.clear_grid()

        row = 0
        col = 0
        max_cols = 3
        item_count = 0

        for product in self.db_products:
            # Business rule: Skip out-of-stock items
            if product["stock"] <= 0:
                continue

            # Business filtering logic
            if category_filter and product["category"] != category_filter:
                continue

            if search_text and search_text.lower() not in product["name"].lower():
                continue

            # Add to view with icon (can be None for placeholder)
            card = self.main_window.page_pos.add_product_button(
                product["name"],
                product["price"],
                product["stock"],
                row, col,
                product["icon"]  # This can be None
            )

            # Business logic: Connect click handler with product data
            card.clicked.connect(lambda checked=False, pid=product["id"], name=product["name"],
                                        price=product["price"]: self.add_to_cart_db(pid, name, price))

            # Business logic: Layout management
            col += 1
            if col >= max_cols:
                col = 0
                row += 1

            item_count += 1

        # Update view with business data
        self.main_window.page_pos.update_item_count(item_count)

    def add_to_cart_db(self, product_id, name, price):
        """Business logic for adding item to cart"""
        if not hasattr(self, 'db_products'):
            return

        # Business logic: Find product and check stock
        product = next((p for p in self.db_products if p['id'] == product_id), None)
        if not product:
            return

        # Business rule: Check stock availability
        if product['stock'] <= 0:
            QMessageBox.warning(self.main_window, "Out of Stock", f"{name} is currently unavailable.")
            return

        table = self.main_window.page_pos.cart_table

        # Business logic: Check if item already in cart
        for row in range(table.rowCount()):
            if table.item(row, 0).text() == name:
                current_qty = int(table.item(row, 1).text())

                # Business rule: Check stock limits
                if current_qty + 1 > product['stock']:
                    QMessageBox.warning(self.main_window, "Limit Reached",
                                        f"Only {product['stock']} items available.")
                    return

                # Business calculation: Update quantity and total
                unit_price = float(table.item(row, 3).text())
                new_qty = current_qty + 1
                new_total = new_qty * unit_price

                table.setItem(row, 1, QTableWidgetItem(str(new_qty)))
                table.setItem(row, 2, QTableWidgetItem(f"{new_total:.2f}"))
                self.recalculate_totals()
                return

        # Business logic: Add new item to cart
        row = table.rowCount()
        table.insertRow(row)
        table.setItem(row, 0, QTableWidgetItem(name))
        table.setItem(row, 1, QTableWidgetItem("1"))
        table.setItem(row, 2, QTableWidgetItem(f"{price:.2f}"))
        table.setItem(row, 3, QTableWidgetItem(f"{price:.2f}"))
        table.setItem(row, 4, QTableWidgetItem(str(product_id)))

        self.recalculate_totals()

    def handle_checkout(self):
        """Business logic for checkout process"""
        table = self.main_window.page_pos.cart_table

        # Business validation: Check if cart is empty
        if table.rowCount() == 0:
            QMessageBox.warning(self.main_window, "Cart Empty", "No items to checkout!")
            return

        # Business calculations: Process cart items
        total_amount = 0.0
        cart_items = []

        for row in range(table.rowCount()):
            name = table.item(row, 0).text()
            qty = int(table.item(row, 1).text())
            price_text = table.item(row, 2).text().replace("₱", "").strip()
            item_total = float(price_text)
            total_amount += item_total
            product_id = int(table.item(row, 4).text())
            unit_price_text = table.item(row, 3).text().replace("₱", "").strip()
            unit_price = float(unit_price_text)

            cart_items.append({
                "product_id": product_id,
                "name": name,
                "qty": qty,
                "price": unit_price,
                "subtotal": item_total
            })

        # Business validation: Check cash input
        try:
            cash_text = self.main_window.page_pos.input_cash.text()
            cash_given = float(cash_text)
        except ValueError:
            QMessageBox.warning(self.main_window, "Invalid Cash", "Please enter a valid amount.")
            return

        # Business rule: Check sufficient cash
        if cash_given < total_amount:
            QMessageBox.warning(self.main_window, "Insufficient Cash",
                                f"Need ₱ {total_amount - cash_given:.2f} more.")
            return

        # Business logic: Generate transaction ID
        txn_id = f"TXN-{datetime.datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

        # Business logic: Get user ID
        user_id = self.authenticated_user["id"] if self.authenticated_user else None

        # Business calculation: Calculate change
        change = cash_given - total_amount

        # Use model to save transaction
        sale_id = self.model.record_sale(
            transaction_id=txn_id,
            cart_items=cart_items,
            total_amount=total_amount,
            cash_received=cash_given,
            change_amount=change,
            user_id=user_id
        )

        # Business logic: Process result
        if sale_id:
            # Success business logic
            QMessageBox.information(
                self.main_window,
                "Success",
                f"Transaction {txn_id} Completed!\n"
                f"Total: ₱ {total_amount:,.2f}\n"
                f"Cash: ₱ {cash_given:,.2f}\n"
                f"Change: ₱ {change:,.2f}"
            )

            # Business operations after successful sale
            self.clear_cart()
            self.main_window.page_pos.input_cash.clear()
            self.load_inventory_from_db()
            self.render_pos_items()

            # Business rule: Update analytics for owners
            if self.current_role == "Owner":
                self.update_dashboard_stats()
                self.update_reports()
        else:
            # Failure business logic
            QMessageBox.critical(self.main_window, "Error", "Failed to record sale!")

    def recalculate_totals(self):
        """Business logic for recalculating cart totals"""
        table = self.main_window.page_pos.cart_table
        total = 0.0
        item_count = 0

        # Business calculation: Sum cart items
        for row in range(table.rowCount()):
            price_item = table.item(row, 2)
            qty_item = table.item(row, 1)

            if price_item:
                text_val = price_item.text().replace("₱", "").strip()
                try:
                    total += float(text_val)
                except ValueError:
                    pass

            if qty_item:
                item_count += int(qty_item.text())

        # Business logic: Update displays with formatted values
        self.main_window.page_pos.lbl_grand_total.setText(f"Total Sale: ₱ {total:,.2f}")
        self.main_window.page_pos.lbl_subtotal.setText(f"₱ {total:,.2f}")

        if hasattr(self.main_window.page_pos, 'update_cart_header'):
            self.main_window.page_pos.update_cart_header(item_count)

        # Business calculation: Calculate change
        try:
            cash_text = self.main_window.page_pos.input_cash.text()
            cash = float(cash_text) if cash_text else 0.0
            change = cash - total
            self.main_window.page_pos.lbl_change.setText(f"₱ {change:,.2f}")
        except ValueError:
            self.main_window.page_pos.lbl_change.setText("₱ 0.00")

    def change_qty(self, delta):
        """Business logic for changing item quantity"""
        table = self.main_window.page_pos.cart_table
        current_row = table.currentRow()
        if current_row < 0:
            return

        item_name = table.item(current_row, 0).text()
        current_qty = int(table.item(current_row, 1).text())
        product_id = int(table.item(current_row, 4).text())

        # Business logic: Find product and check stock
        product = next((p for p in self.db_products if p['id'] == product_id), None)

        # Business rule: Check stock limits when increasing quantity
        if delta > 0 and product and current_qty + delta > product['stock']:
            QMessageBox.warning(self.main_window, "Stock Limit", "Cannot add more. Max stock reached.")
            return

        # Business calculation: Update quantity
        new_qty = current_qty + delta

        # Business logic: Remove item if quantity reaches zero
        if new_qty <= 0:
            table.removeRow(current_row)
        else:
            # Business calculation: Update price
            table.setItem(current_row, 1, QTableWidgetItem(str(new_qty)))
            unit_price = float(table.item(current_row, 3).text())
            new_total = new_qty * unit_price
            table.setItem(current_row, 2, QTableWidgetItem(f"{new_total:.2f}"))

        self.recalculate_totals()

    def handle_search(self, text):
        """Business logic for product search"""
        if not hasattr(self, 'db_products'):
            self.load_inventory_from_db()

        self.render_pos_items(category_filter=None, search_text=text)

    def clear_cart(self):
        """Business logic for clearing cart"""
        self.main_window.page_pos.cart_table.setRowCount(0)
        self.recalculate_totals()

    # ==================================================
    # TRANSACTION HISTORY BUSINESS LOGIC (NEW)
    # ==================================================
    def show_cashier_history(self):
        """Business logic: Show transaction history for cashier"""
        try:
            # Get today's date
            today = datetime.datetime.now().date()

            # Use model to get data
            transactions = self.model.get_sales_by_date_range(today, today)

            if not transactions:
                QMessageBox.information(self.main_window, "No Transactions",
                                        "No transactions found for today.")
                return

            # Business logic: Format and process data
            formatted_transactions = []
            total_amount = 0.0

            for transaction in transactions:
                try:
                    # Check the structure of the transaction data
                    # It should be: [sale_id, txn_id, total, sale_time, cash_received, change_amount, username, items_summary]
                    if len(transaction) >= 8:
                        txn_id = transaction[1]
                        total = float(transaction[2])
                        sale_time = transaction[3]
                        items_summary = transaction[7]  # This should contain the item details
                    else:
                        # If format is different, try to handle it
                        print(f"Unexpected transaction format: {transaction}")
                        continue

                    # Business formatting
                    time_str = str(sale_time)[11:19] if sale_time else "--:--"
                    amount_str = f"₱ {total:,.2f}"

                    # Business rule: Handle missing or empty items summary
                    if not items_summary:
                        items_display = "No item details"
                    elif len(items_summary) > 50:
                        items_display = items_summary[:50] + "..."
                    else:
                        items_display = items_summary

                    formatted_transactions.append({
                        'time': time_str,
                        'transaction_id': txn_id,
                        'items': items_display,
                        'amount': amount_str
                    })

                    # Business calculation: Total amount
                    total_amount += total

                except Exception as e:
                    print(f"Business error formatting transaction {transaction}: {e}")
                    continue

            # Debug: Print what we're getting
            print(f"Found {len(formatted_transactions)} transactions")
            if formatted_transactions:
                print("Sample transaction:", formatted_transactions[0])

            # Create and show GUI dialog
            dialog = TransactionHistoryDialog(self.main_window)
            dialog.update_data(formatted_transactions, total_amount)
            dialog.exec()

        except Exception as e:
            print(f"Business error showing transaction history: {e}")
            QMessageBox.warning(self.main_window, "Error",
                                f"Failed to load transaction history: {str(e)}")

    # ==================================================
    # DASHBOARD BUSINESS LOGIC
    # ==================================================
    def update_dashboard_stats(self):
        """Business logic for updating dashboard statistics"""
        try:
            # Get raw data from model
            raw_today_sales = self.model.get_raw_sales_by_date(datetime.datetime.now().date())
            raw_recent_days = self.model.get_raw_daily_sales_summary(days=4)
            raw_low_stock = self.model.get_raw_products_by_stock_level(max_stock=5)
            raw_out_of_stock = self.model.get_raw_products_by_stock_level(max_stock=0)
            raw_inventory_value = self.model.get_raw_inventory_value()
            raw_recent_sales = self.model.get_sales_by_date_range(
                datetime.datetime.now().date(),
                datetime.datetime.now().date()
            )

            # BUSINESS CALCULATIONS
            # Calculate today's sales
            today_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0

            # Calculate average of last 3 days
            avg_recent_sales = 0.0
            if len(raw_recent_days) > 1:
                recent_sales_excluding_today = [float(day[2]) for day in raw_recent_days[1:]]
                avg_recent_sales = sum(recent_sales_excluding_today) / len(
                    recent_sales_excluding_today) if recent_sales_excluding_today else 0

            # Calculate stock alerts
            low_stock_count = len([p for p in raw_low_stock if p[4] > 0])  # stock > 0 but <= 5
            out_of_stock_count = len(raw_out_of_stock)

            # Calculate inventory value
            inventory_value = sum(
                float(category[3]) for category in raw_inventory_value) if raw_inventory_value else 0.0

            # BUSINESS LOGIC: Calculate sales change percentage
            sales_change = 0
            if avg_recent_sales > 0:
                sales_change = ((today_sales - avg_recent_sales) / avg_recent_sales) * 100

            # BUSINESS DECISIONS: Determine colors and symbols based on business rules
            change_symbol = "↑" if sales_change >= 0 else "↓"
            change_color = "#14532D" if sales_change >= 0 else "#8B0000"

            subtitle_text = f"{change_symbol} {abs(sales_change):.1f}% vs avg" if avg_recent_sales > 0 else "First sale today!"

            # Update view with business data
            self.main_window.page_dash.card_sales.update_data(
                f"₱ {today_sales:,.2f}",
                subtitle_text,
                change_color
            )

            # Business logic for stock alerts
            total_alerts = low_stock_count + out_of_stock_count
            subtitle = f"{low_stock_count} low, {out_of_stock_count} out"
            subtitle_color = "#8B0000" if total_alerts > 0 else "#14532D"
            self.main_window.page_dash.card_stock.update_data(
                str(total_alerts),
                subtitle,
                subtitle_color
            )

            # Update inventory value card
            self.main_window.page_dash.card_inventory_value.update_data(
                f"₱ {inventory_value:,.2f}",
                "Total Stock Value",
                "#93C5FD"
            )

            # BUSINESS LOGIC: Format recent transactions for display
            self.update_recent_transactions_table(raw_recent_sales)

        except Exception as e:
            print(f"Business error updating dashboard: {e}")

    def update_recent_transactions_table(self, raw_sales):
        """Business logic for formatting transaction data for display"""
        table = self.main_window.page_dash.dash_table
        table.setRowCount(0)

        for i, sale in enumerate(raw_sales[:5]):  # Business rule: Show only 5 most recent
            sale_id, txn_id, total, sale_time, cash_received, change_amount, username, items_summary = sale

            # Business formatting: Format time
            time_str = str(sale_time)[11:19] if sale_time else "N/A"

            # Business formatting: Truncate items if too long
            items_display = items_summary
            if items_summary and len(items_summary) > 50:
                items_display = items_summary[:50] + "..."

            # Business formatting: Format amount
            amount_str = f"₱ {float(total):.2f}"

            # Update view
            table.insertRow(i)
            table.setItem(i, 0, QTableWidgetItem(time_str))
            table.setItem(i, 1, QTableWidgetItem(txn_id))
            table.setItem(i, 2, QTableWidgetItem(items_display))
            table.setItem(i, 3, QTableWidgetItem(amount_str))

    # ==================================================
    # REPORTS BUSINESS LOGIC
    # ==================================================
    def update_reports(self):
        """Business logic for updating reports with analytics"""
        try:
            today = datetime.datetime.now()
            start_of_month = today.replace(day=1)
            start_of_year = today.replace(month=1, day=1)  # ✅ For yearly sales

            # Get today's sales
            raw_today_sales = self.model.get_raw_sales_by_date(today.date())
            daily_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0

            # Get monthly sales
            raw_monthly_sales = self.model.get_sales_by_date_range(
                start_of_month.date(),
                today.date()
            )

            # Get yearly sales
            raw_yearly_sales = self.model.get_sales_by_date_range(
                start_of_year.date(),
                today.date()
            )
            yearly_sales = sum(float(sale[2]) for sale in raw_yearly_sales) if raw_yearly_sales else 0.0

            raw_top_products = self.model.get_raw_top_selling_products(
                limit=200,
                start_date=start_of_month.date(),
                end_date=today.date()
            )
            raw_category_sales = self.model.get_raw_sales_by_category(
                start_date=start_of_month.date(),
                end_date=today.date()
            )

            # BUSINESS CALCULATIONS
            monthly_sales = sum(float(sale[2]) for sale in raw_monthly_sales) if raw_monthly_sales else 0.0
            txn_count = len(raw_monthly_sales)
            avg_basket = monthly_sales / txn_count if txn_count > 0 else 0.0

            # Business projection logic
            days_in_month = 30
            if today.day > 0:
                daily_avg = monthly_sales / today.day
                projected_sales = daily_avg * days_in_month
            else:
                projected_sales = 0.0

            # Business logic: Determine top category and process category data
            top_category = "General"
            category_data = {}

            if raw_category_sales:
                top_category = raw_category_sales[0][0] if raw_category_sales[0][0] else "General"

                # Process all categories
                for cat_row in raw_category_sales:
                    if len(cat_row) >= 3:
                        category = cat_row[0]
                        items_sold = int(cat_row[1]) if cat_row[1] else 0
                        revenue = float(cat_row[2]) if cat_row[2] else 0.0
                        category_data[category] = {
                            'revenue': revenue,
                            'items_sold': items_sold
                        }

            # Prepare analytics data for view
            analytics_data = {
                'monthly_sales': monthly_sales,
                'avg_basket': avg_basket,
                'projected_sales': projected_sales,
                'top_category': top_category,
                'daily_sales': daily_sales,
                'yearly_sales': yearly_sales,
                'category_data': category_data
            }

            # Business logic: Format top products with prices
            formatted_products = []
            for item in raw_top_products[:5]:
                try:
                    if len(item) >= 3:
                        name = str(item[0])
                        qty = int(item[1])
                        revenue = float(item[2])
                        price = revenue / qty if qty > 0 else 0.0
                        formatted_products.append((name, qty, price))
                except Exception as e:
                    print(f"Business error formatting product: {e}")
                    continue

            # Update view with business data
            self.main_window.page_rep.update_financial_summary(monthly_sales, analytics_data)

            if formatted_products:
                self.main_window.page_rep.update_bar_graph_with_prices(formatted_products)

        except Exception as e:
            print(f"Business error updating reports: {e}")

    # ==================================================
    # ANALYTICS BUSINESS LOGIC
    # ==================================================
    def show_sales_details(self):
        """Business logic for showing detailed sales analytics"""
        try:
            # Get raw data
            today = datetime.datetime.now().date()
            yesterday = today - datetime.timedelta(days=1)

            raw_today_sales = self.model.get_raw_sales_by_date(today)
            raw_yesterday_sales = self.model.get_raw_sales_by_date(yesterday)
            raw_weekly_sales = self.model.get_sales_by_date_range(
                today - datetime.timedelta(days=7),
                today
            )
            raw_monthly_sales = self.model.get_sales_by_date_range(
                today.replace(day=1),
                today
            )
            raw_recent_sales = self.model.get_sales_by_date_range(
                today,
                today
            )

            # BUSINESS CALCULATIONS
            today_sales = sum(float(sale[0]) for sale in raw_today_sales) if raw_today_sales else 0.0
            yesterday_sales = sum(float(sale[0]) for sale in raw_yesterday_sales) if raw_yesterday_sales else 0.0
            weekly_sales = sum(float(sale[2]) for sale in raw_weekly_sales) if raw_weekly_sales else 0.0
            monthly_sales = sum(float(sale[2]) for sale in raw_monthly_sales) if raw_monthly_sales else 0.0

            # Business metrics
            avg_transaction = today_sales / len(raw_recent_sales) if raw_recent_sales else 0

            # Business analysis: Hourly breakdown
            hourly_sales = {}
            for sale in raw_recent_sales:
                total = float(sale[2])
                sale_time = sale[3]
                if sale_time:
                    hour = sale_time.hour
                    hourly_sales[hour] = hourly_sales.get(hour, 0.0) + total

            # Build business report
            details = "📊 SALES DETAILS\n"
            details += "═" * 40 + "\n\n"
            details += "📈 Sales Overview:\n"
            details += f"• Today: ₱ {today_sales:,.2f}\n"
            details += f"• Yesterday: ₱ {yesterday_sales:,.2f}\n"
            details += f"• This Week: ₱ {weekly_sales:,.2f}\n"
            details += f"• This Month: ₱ {monthly_sales:,.2f}\n\n"
            details += "📊 Performance Metrics:\n"
            details += f"• Total Transactions: {len(raw_recent_sales)}\n"
            details += f"• Avg. Transaction: ₱ {avg_transaction:,.2f}\n"

            # Business insight: Calculate daily change
            if yesterday_sales > 0:
                change = ((today_sales - yesterday_sales) / yesterday_sales) * 100
                details += f"• Daily Change: {change:+.1f}%\n\n"

            # Business insight: Top performing hours
            if hourly_sales:
                details += "⏰ Top Hours (Today):\n"
                sorted_hours = sorted(hourly_sales.items(), key=lambda x: x[1], reverse=True)[:5]
                for hour, amount in sorted_hours:
                    details += f"• {hour:02d}:00 - {hour + 1:02d}:00: ₱ {amount:,.2f}\n"

            QMessageBox.information(self.main_window, "Sales Analytics", details)

        except Exception as e:
            print(f"Business error showing sales details: {e}")

    def show_low_stock_details(self):
        """Business logic for low stock analysis"""
        try:
            # Get raw data
            raw_low_stock = self.model.get_raw_products_by_stock_level(max_stock=5)
            raw_out_of_stock = self.model.get_raw_products_by_stock_level(max_stock=0)

            # Business logic: Categorize stock levels
            critical_items = []
            warning_items = []

            for product in raw_low_stock:
                product_id, name, category, price, stock, expiry = product

                # Business rules for urgency
                if stock == 0:
                    critical_items.append((name, category, price, stock))
                elif stock < 3:
                    warning_items.append((name, category, price, stock))
                elif stock < 5:
                    warning_items.append((name, category, price, stock))

            # Build business report
            details = "⚠️ STOCK ALERTS\n"
            details += "═" * 40 + "\n\n"

            # Business logic: Show critical items first
            if critical_items:
                details += "🔴 OUT OF STOCK (URGENT):\n"
                for name, category, price, stock in critical_items[:10]:
                    details += f"• {name}\n"
                    details += f"  Category: {category} | Last Price: ₱ {float(price):.2f}\n"
                    details += f"  Status: SOLD OUT (0 units)\n\n"

            # Business logic: Show warnings
            if warning_items:
                details += "🟡 LOW STOCK (Restock Soon):\n"
                for name, category, price, stock in warning_items[:10]:
                    urgency = "CRITICAL" if stock < 2 else "HIGH" if stock < 5 else "MEDIUM"
                    icon = "🔴" if stock < 2 else "🟡" if stock < 5 else "🟢"

                    details += f"{icon} {name}\n"
                    details += f"  Category: {category} | Stock: {stock} units\n"
                    details += f"  Price: ₱ {float(price):.2f} | Urgency: {urgency}\n\n"

            # Business summary
            details += "📋 SUMMARY:\n"
            details += f"• Total Alerts: {len(critical_items) + len(warning_items)}\n"
            details += f"• Out of Stock: {len(critical_items)} items\n"
            details += f"• Low Stock: {len(warning_items)} items\n\n"
            details += "💡 Recommendation: Consider restocking soonest."

            # Business decision: Show appropriate message type
            if critical_items:
                QMessageBox.warning(self.main_window, "Stock Alerts - URGENT", details)
            else:
                QMessageBox.warning(self.main_window, "Stock Alerts", details)

        except Exception as e:
            print(f"Business error showing low stock details: {e}")

    def show_inventory_value_details(self):
        """Business logic for inventory value analysis"""
        try:
            # Get raw data
            raw_inventory_value = self.model.get_raw_inventory_value()
            raw_products = self.model.get_all_products()

            # BUSINESS CALCULATIONS
            total_value = 0.0
            category_totals = {}
            high_value_items = []

            for category, item_count, total_stock, category_value in raw_inventory_value:
                total_value += float(category_value)
                category_totals[category] = float(category_value)

            # Business logic: Identify high-value items
            for product in raw_products:
                product_id, name, category, price, stock, expiry = product
                item_value = float(price) * stock

                # Business rule: Items worth more than ₱1,000 are high-value
                if item_value > 1000:
                    high_value_items.append((name, item_value, stock))

            # Sort by business priority (value)
            high_value_items.sort(key=lambda x: x[1], reverse=True)

            # Calculate business metrics
            avg_item_value = total_value / len(raw_products) if raw_products else 0.0
            stock_turnover = self.calculate_stock_turnover()

            # Build business report
            details = "💰 INVENTORY VALUE ANALYSIS\n"
            details += "═" * 40 + "\n\n"
            details += "📦 Overall Inventory:\n"
            details += f"• Total Value: ₱ {total_value:,.2f}\n"
            details += f"• Total Items: {len(raw_products)}\n"
            details += f"• Avg. Item Value: ₱ {avg_item_value:,.2f}\n\n"
            details += "📊 Value by Category:\n"

            for category, value in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
                percentage = (value / total_value * 100) if total_value > 0 else 0
                details += f"• {category}: ₱ {value:,.2f} ({percentage:.1f}%)\n"

            # Business insight: High-value items
            if high_value_items:
                details += "\n🏆 High-Value Items (>₱1,000):\n"
                for name, value, stock in high_value_items[:5]:
                    details += f"• {name}\n"
                    details += f"  Value: ₱ {value:,.2f} | Stock: {stock}\n"

            # Business health assessment
            details += "\n📅 Inventory Health:\n"
            details += f"• Stock Turnover: {stock_turnover:.1f}x\n"

            # Business decision: Determine health status
            if stock_turnover > 2.0:
                details += "• Status: Excellent - Fast moving inventory\n"
            elif stock_turnover > 1.0:
                details += "• Status: Good - Healthy turnover\n"
            else:
                details += "• Status: Needs Attention - Slow moving\n"

            QMessageBox.information(self.main_window, "Inventory Value Analysis", details)

        except Exception as e:
            print(f"Business error showing inventory details: {e}")

    def calculate_stock_turnover(self):
        """Business logic for calculating stock turnover ratio"""
        try:
            today = datetime.datetime.now()
            start_of_month = today.replace(day=1)

            raw_monthly_sales = self.model.get_sales_by_date_range(
                start_of_month.date(),
                today.date()
            )

            monthly_sales = sum(float(sale[2]) for sale in raw_monthly_sales) if raw_monthly_sales else 0.0

            raw_inventory_value = self.model.get_raw_inventory_value()
            avg_inventory = sum(
                float(category[3]) for category in raw_inventory_value) / 2 if raw_inventory_value else 0.0

            return monthly_sales / avg_inventory if avg_inventory > 0 else 0.0
        except:
            return 0.0

    # ==================================================
    # SETUP CONNECTIONS
    # ==================================================
    def setup_pos_connections(self):
        """Setup POS signal connections"""
        self.main_window.page_pos.btn_checkout.clicked.connect(self.handle_checkout)
        self.main_window.page_pos.btn_clear.clicked.connect(self.clear_cart)
        self.main_window.page_pos.btn_food.clicked.connect(lambda: self.render_pos_items("Food"))
        self.main_window.page_pos.btn_essentials.clicked.connect(lambda: self.render_pos_items("Essentials"))
        self.main_window.page_pos.btn_beverages.clicked.connect(lambda: self.render_pos_items("Beverages"))
        self.main_window.page_pos.search_input.textChanged.connect(self.handle_search)
        self.main_window.page_pos.input_cash.textChanged.connect(lambda: self.recalculate_totals())
        self.main_window.page_pos.btn_plus.clicked.connect(lambda: self.change_qty(1))
        self.main_window.page_pos.btn_minus.clicked.connect(lambda: self.change_qty(-1))

    def setup_inventory_connections(self):
        """Setup inventory signal connections"""
        self.main_window.page_inv.item_add_requested.connect(self.add_inv_item_db)
        self.main_window.page_inv.item_edit_requested.connect(self.edit_inv_item_db)
        self.main_window.page_inv.item_delete_requested.connect(self.delete_inv_item_db)
        self.main_window.page_inv.refresh_requested.connect(self.load_inventory_from_db)

    def setup_dashboard_connections(self):
        """Setup dashboard signal connections"""
        self.main_window.page_dash.sales_card_clicked.connect(self.show_sales_details)
        self.main_window.page_dash.stock_card_clicked.connect(self.show_low_stock_details)
        self.main_window.page_dash.inventory_card_clicked.connect(self.show_inventory_value_details)
        self.main_window.btn_dash.clicked.connect(self.update_dashboard_stats)

    def setup_reports_connections(self):
        """Setup reports signal connections"""
        self.main_window.btn_rep.clicked.connect(self.update_reports)

    def refresh_inventory_table(self):
        """Business logic for refreshing inventory table display"""
        if not hasattr(self, 'db_products'):
            return

        self.main_window.page_inv.clear_table()
        for product in self.db_products:
            self.main_window.page_inv.add_row(
                product['id'],
                product['name'],
                product['category'],
                product['price'],
                product['stock'],
                product['expiry']
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet("""
    QMessageBox {
        background-color: white;
    }
    QMessageBox QLabel {
        color: black;
        font-size: 14px;
    }
    QMessageBox QPushButton {
        color: black;
        background-color: #E5E7EB;
        padding: 6px 16px;
        border-radius: 6px;
        font-weight: bold;
    }
    QMessageBox QPushButton:hover {
        background-color: #D1D5DB;
    }
    """)

    controller = AppController()
    sys.exit(app.exec())
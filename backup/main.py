import sys
import random
import datetime
from PyQt6.QtWidgets import QApplication, QTableWidgetItem, QMessageBox
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QByteArray, Qt

# --- IMPORTS ---
from model import TodoModel
from view_login import LoginView
from view_system import MainSystemView


class AppController:
    def __init__(self):
        try:
            self.model = TodoModel()
            self.login_view = LoginView()
            self.current_role = None
            self.authenticated_user = None

            # Connect Login
            self.login_view.login_btn.clicked.connect(self.handle_login)
            self.login_view.show()

        except Exception as e:
            print(f"Error initializing application: {e}")
            QMessageBox.critical(None, "Startup Error",
                                 f"Cannot connect to database.\n\nError: {str(e)}")
            sys.exit(1)

    # --- LOGIN LOGIC ---
    def handle_login(self):
        u = self.login_view.user_input.text()
        p = self.login_view.pass_input.text()

        if not u or not p:
            self.login_view.show_error("Please fill all fields")
            return

        # Use the database model to check login
        user = self.model.check_login(u, p)
        if not user:
            self.login_view.show_error("Invalid username or password")
            return

        self.authenticated_user = user
        self.current_role = user["role"]

        self.login_view.show_success("Login Successful!")
        self.open_system_for_role(self.current_role)

    def open_system_for_role(self, role):
        """Open system with role-specific restrictions"""
        self.login_view.close()
        self.main_window = MainSystemView()

        # Load data from database
        self.load_inventory_from_db()

        # Apply role-based restrictions
        if role == "Cashier":  # Note: Database uses "Cashier" not "User"
            self.main_window.btn_dash.hide()
            self.main_window.btn_inv.hide()
            self.main_window.btn_rep.hide()
            self.main_window.stack.setCurrentIndex(1)  # Start at POS
            self.main_window.btn_logo.clicked.disconnect()
        else:  # Owner
            self.main_window.stack.setCurrentIndex(0)  # Start at Dashboard
            self.update_dashboard_stats()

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

        # Connect Dashboard actions (Owner only)
        if role == "Owner":
            self.main_window.btn_dash.clicked.connect(self.update_dashboard_stats)
            self.main_window.btn_rep.clicked.connect(self.update_reports)

        # Connect Inventory actions
        self.main_window.page_inv.item_add_requested.connect(self.add_inv_item_db)
        self.main_window.page_inv.item_edit_requested.connect(self.edit_inv_item_db)
        self.main_window.page_inv.item_delete_requested.connect(self.delete_inv_item_db)

        # Connect refresh button
        self.main_window.page_inv.btn_refresh.clicked.connect(self.load_inventory_from_db)

        self.main_window.show()

    # ==========================================
    # DATABASE INVENTORY METHODS
    # ==========================================
    def load_inventory_from_db(self):

        try:
            products = self.model.get_all_products()
            self.db_products = []

            for prod in products:
                product_id, name, category, price, stock, expiry = prod

                # Convert to dictionary format similar to your demo data
                self.db_products.append({
                    "id": product_id,
                    "name": name,
                    "category": category,
                    "price": float(price),
                    "stock": stock,
                    "expiry": expiry,
                    "icon": self.get_icon_for_category(category)
                })

            # Update inventory table
            self.refresh_inventory_table()
            print(f"✓ Loaded {len(self.db_products)} products from database")

        except Exception as e:
            print(f"Error loading inventory: {e}")
            QMessageBox.warning(self.main_window, "Error", f"Failed to load inventory: {str(e)}")

    def get_icon_for_category(self, category):
        """Get icon for product category"""
        # Your icon loading logic here
        if category == "Food":
            return self.icon_food if hasattr(self, 'icon_food') else QPixmap()
        elif category == "Beverages":
            return self.icon_drink if hasattr(self, 'icon_drink') else QPixmap()
        else:  # Essentials
            return self.icon_essential if hasattr(self, 'icon_essential') else QPixmap()

    def refresh_inventory_table(self):
        """Reload inventory table from database products"""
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

    def add_inv_item_db(self, data):
        """Add new product to database"""
        try:
            success = self.model.add_product(
                name=data['name'],
                category=data['category'],
                price=data['price'],
                stock=data['stock'],
                expiry=data['expiry']
            )

            if success:
                QMessageBox.information(self.main_window, "Success", f"Product '{data['name']}' added successfully!")
                self.load_inventory_from_db()  # Reload from DB
                self.render_pos_items()  # Update POS view
            else:
                QMessageBox.warning(self.main_window, "Error", "Failed to add product. It might already exist.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to add product: {str(e)}")

    def edit_inv_item_db(self, item_id, data):
        """Edit existing product in database"""
        try:
            success = self.model.update_product(
                product_id=item_id,
                name=data['name'],
                category=data['category'],
                price=data['price'],
                stock=data['stock'],
                expiry=data['expiry']
            )

            if success:
                QMessageBox.information(self.main_window, "Success", "Product updated successfully!")
                self.load_inventory_from_db()
                self.render_pos_items()
            else:
                QMessageBox.warning(self.main_window, "Error", "Failed to update product.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to update product: {str(e)}")

    def delete_inv_item_db(self, item_id):
        """Delete product from database"""
        try:
            # Ask for confirmation
            reply = QMessageBox.question(
                self.main_window,
                "Confirm Delete",
                "Are you sure you want to delete this product?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                success = self.model.delete_product(item_id)
                if success:
                    QMessageBox.information(self.main_window, "Success", "Product deleted successfully!")
                    self.load_inventory_from_db()
                    self.render_pos_items()
                else:
                    QMessageBox.warning(self.main_window, "Error", "Failed to delete product.")

        except Exception as e:
            QMessageBox.critical(self.main_window, "Error", f"Failed to delete product: {str(e)}")

    # ==========================================
    # POS SYSTEM METHODS (Updated for Database)
    # ==========================================
    def render_pos_items(self, category_filter=None, search_text=""):
        """Render products from database to POS grid"""
        if not hasattr(self, 'db_products'):
            self.load_inventory_from_db()

        self.main_window.page_pos.clear_grid()

        row = 0
        col = 0
        max_cols = 3
        item_count = 0

        for product in self.db_products:
            if product["stock"] <= 0:
                continue  # Skip out-of-stock items

            if category_filter and product["category"] != category_filter:
                continue

            if search_text and search_text.lower() not in product["name"].lower():
                continue

            card = self.main_window.page_pos.add_product_button(
                product["name"],
                product["price"],
                product["stock"],
                row, col,
                product["icon"]
            )

            # Pass product ID and details to click handler
            card.clicked.connect(lambda checked=False, pid=product["id"], name=product["name"],
                                        price=product["price"]: self.add_to_cart_db(pid, name, price))

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

            item_count += 1

        self.main_window.page_pos.update_item_count(item_count)

    def add_to_cart_db(self, product_id, name, price):
        """Add product to cart using database product ID"""
        if not hasattr(self, 'db_products'):
            return

        # Find product in our local list
        product = next((p for p in self.db_products if p['id'] == product_id), None)
        if not product:
            return

        if product['stock'] <= 0:
            QMessageBox.warning(self.main_window, "Out of Stock", f"{name} is currently unavailable.")
            return

        table = self.main_window.page_pos.cart_table

        # Check if item already in cart
        for row in range(table.rowCount()):
            if table.item(row, 0).text() == name:
                current_qty = int(table.item(row, 1).text())
                if current_qty + 1 > product['stock']:
                    QMessageBox.warning(self.main_window, "Limit Reached",
                                        f"Only {product['stock']} items available.")
                    return

                unit_price = float(table.item(row, 3).text())
                new_qty = current_qty + 1
                new_total = new_qty * unit_price

                table.setItem(row, 1, QTableWidgetItem(str(new_qty)))
                table.setItem(row, 2, QTableWidgetItem(f"{new_total:.2f}"))
                self.recalculate_totals()
                return

        # Add new row
        row = table.rowCount()
        table.insertRow(row)
        table.setItem(row, 0, QTableWidgetItem(name))
        table.setItem(row, 1, QTableWidgetItem("1"))
        table.setItem(row, 2, QTableWidgetItem(f"{price:.2f}"))
        table.setItem(row, 3, QTableWidgetItem(f"{price:.2f}"))  # Hidden unit price
        table.setItem(row, 4, QTableWidgetItem(str(product_id)))  # Hidden product ID

        self.recalculate_totals()

    def handle_checkout(self):
        """Process checkout using database"""
        table = self.main_window.page_pos.cart_table
        if table.rowCount() == 0:
            QMessageBox.warning(self.main_window, "Cart Empty", "No items to checkout!")
            return

        # Calculate total and prepare cart items
        total_amount = 0.0
        cart_items = []

        for row in range(table.rowCount()):
            name = table.item(row, 0).text()
            qty = int(table.item(row, 1).text())
            price_text = table.item(row, 2).text().replace("₱", "").strip()
            item_total = float(price_text)
            total_amount += item_total

            # Get product ID from hidden column
            product_id = int(table.item(row, 4).text())

            # Get unit price from hidden column
            unit_price_text = table.item(row, 3).text().replace("₱", "").strip()
            unit_price = float(unit_price_text)

            cart_items.append({
                "product_id": product_id,
                "name": name,
                "qty": qty,
                "price": unit_price,  # Already a float
                "subtotal": item_total  # Already a float
            })

        # Check cash input
        try:
            cash_text = self.main_window.page_pos.input_cash.text()
            cash_given = float(cash_text)
        except ValueError:
            QMessageBox.warning(self.main_window, "Invalid Cash", "Please enter a valid amount.")
            return

        if cash_given < total_amount:
            QMessageBox.warning(self.main_window, "Insufficient Cash",
                                f"Need ₱ {total_amount - cash_given:.2f} more.")
            return

        # Generate transaction ID
        txn_id = f"TXN-{datetime.datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

        # Get user ID if logged in
        user_id = self.authenticated_user["id"] if self.authenticated_user else None

        # Calculate change
        change = cash_given - total_amount

        # Record sale in database - ALL VALUES ARE NOW FLOATS
        sale_id = self.model.record_sale(
            transaction_id=txn_id,
            cart_items=cart_items,
            total_amount=total_amount,  # Float
            cash_received=cash_given,  # Float
            change_amount=change,  # Float
            user_id=user_id
        )

        if sale_id:
            QMessageBox.information(
                self.main_window,
                "Success",
                f"Transaction {txn_id} Completed!\n"
                f"Total: ₱ {total_amount:,.2f}\n"
                f"Cash: ₱ {cash_given:,.2f}\n"
                f"Change: ₱ {change:,.2f}"
            )

            # Clear cart and update views
            self.clear_cart()
            self.main_window.page_pos.input_cash.clear()

            # Refresh data from database
            self.load_inventory_from_db()
            self.render_pos_items()
            self.update_dashboard_stats()
            self.update_reports()
        else:
            QMessageBox.critical(self.main_window, "Error", "Failed to record sale in database!")

    def clear_cart(self):
        """Clear the shopping cart"""
        self.main_window.page_pos.cart_table.setRowCount(0)
        self.recalculate_totals()

    def recalculate_totals(self):
        """Recalculate cart totals"""
        table = self.main_window.page_pos.cart_table
        total = 0.0
        item_count = 0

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

        # Update displays
        self.main_window.page_pos.lbl_grand_total.setText(f"Total Sale: ₱ {total:,.2f}")
        self.main_window.page_pos.lbl_subtotal.setText(f"₱ {total:,.2f}")

        # Update cart header
        if hasattr(self.main_window.page_pos, 'update_cart_header'):
            self.main_window.page_pos.update_cart_header(item_count)

        # Calculate change
        try:
            cash_text = self.main_window.page_pos.input_cash.text()
            cash = float(cash_text) if cash_text else 0.0
            change = cash - total
            self.main_window.page_pos.lbl_change.setText(f"₱ {change:,.2f}")
        except ValueError:
            self.main_window.page_pos.lbl_change.setText("₱ 0.00")

    def change_qty(self, delta):
        """Change quantity of selected item in cart"""
        table = self.main_window.page_pos.cart_table
        current_row = table.currentRow()
        if current_row < 0:
            return

        item_name = table.item(current_row, 0).text()
        current_qty = int(table.item(current_row, 1).text())
        product_id = int(table.item(current_row, 4).text())

        # Find product in database
        product = next((p for p in self.db_products if p['id'] == product_id), None)

        if delta > 0 and product and current_qty + delta > product['stock']:
            QMessageBox.warning(self.main_window, "Stock Limit", "Cannot add more. Max stock reached.")
            return

        new_qty = current_qty + delta

        if new_qty <= 0:
            table.removeRow(current_row)
        else:
            table.setItem(current_row, 1, QTableWidgetItem(str(new_qty)))
            unit_price = float(table.item(current_row, 3).text())
            new_total = new_qty * unit_price
            table.setItem(current_row, 2, QTableWidgetItem(f"{new_total:.2f}"))

        self.recalculate_totals()

    def handle_search(self, text):
        """Handle product search"""
        if not hasattr(self, 'db_products'):
            self.load_inventory_from_db()

        self.render_pos_items(category_filter=None, search_text=text)

    # ==========================================
    # DASHBOARD METHODS (Updated for Database)
    # ==========================================
    def update_dashboard_stats(self):
        """Update dashboard with data from database"""
        try:
            # Get data from database
            today_sales = self.model.get_sales_today()
            monthly_sales = self.model.get_sales_this_month()
            low_stock_count = len(self.model.get_low_stock_products())

            # Get recent sales
            recent_sales = self.model.get_recent_sales(limit=5)

            # Update dashboard cards
            if hasattr(self.main_window.page_dash, 'card_sales'):
                self.main_window.page_dash.card_sales.update_data(
                    f"₱ {today_sales:,.2f}",
                    "Today's Sales",
                    "green" if today_sales > 0 else "gray"
                )

                self.main_window.page_dash.card_stock.update_data(
                    str(low_stock_count),
                    "Low Stock Items" if low_stock_count > 0 else "Stock Healthy",
                    "red" if low_stock_count > 0 else "green"
                )

                self.main_window.page_dash.card_trans.update_data(
                    str(len(recent_sales)),
                    "Recent Transactions",
                    "blue"
                )

            # Update recent transactions table
            table = self.main_window.page_dash.dash_table
            table.setRowCount(0)

            for i, sale in enumerate(recent_sales):
                txn_id, total, sale_time, username, items = sale
                table.insertRow(i)
                table.setItem(i, 0, QTableWidgetItem(sale_time.strftime("%H:%M:%S")))
                table.setItem(i, 1, QTableWidgetItem(txn_id))
                table.setItem(i, 2, QTableWidgetItem(items[:50] + "..." if len(items) > 50 else items))
                table.setItem(i, 3, QTableWidgetItem(f"₱ {float(total):.2f}"))

        except Exception as e:
            print(f"Error updating dashboard: {e}")

    def update_reports(self):
        """Update reports page with database data"""
        try:
            # Switch to reports page
            self.main_window.stack.setCurrentIndex(3)

            # Get data from database
            top_products = self.model.get_top_selling_products(5)
            monthly_sales = self.model.get_sales_this_month()

            # Update reports page (only call existing methods)
            self.main_window.page_rep.update_bar_graph(top_products)
            self.main_window.page_rep.update_financial_summary(monthly_sales)

        except Exception as e:
            print(f"Error updating reports: {e}")
            QMessageBox.warning(self.main_window, "Error", f"Failed to load reports: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Global styles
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
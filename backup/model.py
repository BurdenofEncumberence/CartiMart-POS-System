import mysql.connector
from datetime import datetime


class TodoModel:
    def __init__(self):
        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "",
            "database": "todoapp"
        }

        self.conn = None
        self.cursor = None

        self.connect_db()
        self.setup_tables()  # This will create missing tables/columns

    # ==================================================
    # DATABASE CONNECTION
    # ==================================================
    def connect_db(self):
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("✓ Database connected successfully")

        except mysql.connector.Error as err:
            print(f"✗ Database connection error: {err}")
            raise

    # ==================================================
    # TABLE SETUP - ADAPTED TO YOUR EXISTING STRUCTURE
    # ==================================================
    def setup_tables(self):
        try:
            # Check and add missing columns to existing tables
            self.add_missing_columns()

            # Create sale_items table if it doesn't exist with proper structure
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    sale_id INT,
                    product_id INT,
                    product_name VARCHAR(255),
                    qty INT,
                    unit_price DECIMAL(10,2),
                    subtotal DECIMAL(10,2),
                    FOREIGN KEY (sale_id) REFERENCES sales(sale_id) ON DELETE CASCADE
                )
            """)

            # Ensure cashier user exists
            self.seed_users()

            self.conn.commit()
            print("✓ Database tables verified/updated")

        except Exception as e:
            print(f"Error setting up tables: {e}")
            self.conn.rollback()

    def add_missing_columns(self):
        """Add missing columns to existing tables"""
        try:
            # Check if cash_received column exists in sales table
            self.cursor.execute("SHOW COLUMNS FROM sales LIKE 'cash_received'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sales ADD COLUMN cash_received DECIMAL(10,2) DEFAULT 0")
                print("✓ Added cash_received column to sales table")

            # Check if change_amount column exists in sales table
            self.cursor.execute("SHOW COLUMNS FROM sales LIKE 'change_amount'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sales ADD COLUMN change_amount DECIMAL(10,2) DEFAULT 0")
                print("✓ Added change_amount column to sales table")

            # Check if user_id column exists in sales table
            self.cursor.execute("SHOW COLUMNS FROM sales LIKE 'user_id'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sales ADD COLUMN user_id INT DEFAULT NULL")
                print("✓ Added user_id column to sales table")

            # Check if sale_items has product_id column
            self.cursor.execute("SHOW COLUMNS FROM sale_items LIKE 'product_id'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sale_items ADD COLUMN product_id INT DEFAULT NULL")
                print("✓ Added product_id column to sale_items table")

            # Check if sale_items has unit_price column
            self.cursor.execute("SHOW COLUMNS FROM sale_items LIKE 'unit_price'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sale_items ADD COLUMN unit_price DECIMAL(10,2) DEFAULT 0")
                print("✓ Added unit_price column to sale_items table")

            # Check if sale_items has subtotal column
            self.cursor.execute("SHOW COLUMNS FROM sale_items LIKE 'subtotal'")
            if not self.cursor.fetchone():
                self.cursor.execute("ALTER TABLE sale_items ADD COLUMN subtotal DECIMAL(10,2) DEFAULT 0")
                print("✓ Added subtotal column to sale_items table")

        except Exception as e:
            print(f"Error adding columns: {e}")

    # ==================================================
    # SEED INITIAL DATA
    # ==================================================
    def seed_users(self):
        """Ensure both admin and cashier users exist"""
        try:
            # Check if admin exists
            self.cursor.execute("SELECT username FROM users WHERE username='admin'")
            if not self.cursor.fetchone():
                self.cursor.execute(
                    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    ("admin", "12345", "Owner")
                )
                print("✓ Created admin user")

            # Check if cashier exists
            self.cursor.execute("SELECT username FROM users WHERE username='cashier'")
            if not self.cursor.fetchone():
                self.cursor.execute(
                    "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    ("cashier", "12345", "Cashier")
                )
                print("✓ Created cashier user")

            self.conn.commit()

        except Exception as e:
            print(f"Error seeding users: {e}")

    # ==================================================
    # USER AUTHENTICATION
    # ==================================================
    def check_login(self, username, password):
        try:
            self.cursor.execute(
                "SELECT user_id, username, role FROM users WHERE username=%s AND password=%s",
                (username, password)
            )
            row = self.cursor.fetchone()
            if row:
                return {"id": row[0], "username": row[1], "role": row[2]}
            return None
        except Exception as e:
            print(f"Login error: {e}")
            return None

    # ==================================================
    # PRODUCTS / INVENTORY
    # ==================================================
    def get_all_products(self):
        """Get all products from your existing products table"""
        try:
            self.cursor.execute("""
                SELECT id, name, category, price, stock, expiry_date 
                FROM products 
                ORDER BY category, name
            """)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error getting products: {e}")
            return []

    def get_product_by_id(self, product_id):
        """Get single product by ID"""
        try:
            self.cursor.execute(
                "SELECT id, name, category, price, stock, expiry_date FROM products WHERE id = %s",
                (product_id,)
            )
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting product: {e}")
            return None

    def get_product_by_name(self, product_name):
        """Get product by name"""
        try:
            self.cursor.execute(
                "SELECT id, name, category, price, stock FROM products WHERE name = %s",
                (product_name,)
            )
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error getting product by name: {e}")
            return None

    def add_product(self, name, category, price, stock, expiry=None):
        """Add new product to inventory"""
        try:
            self.cursor.execute(
                """INSERT INTO products (name, category, price, stock, expiry_date) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (name, category, price, stock, expiry)
            )
            self.conn.commit()
            return True
        except mysql.connector.Error as err:
            print(f"Error adding product: {err}")
            return False

    def update_product(self, product_id, name, category, price, stock, expiry=None):
        """Update existing product"""
        try:
            self.cursor.execute(
                """UPDATE products 
                   SET name=%s, category=%s, price=%s, stock=%s, expiry_date=%s 
                   WHERE id=%s""",
                (name, category, price, stock, expiry, product_id)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error updating product: {e}")
            return False

    def delete_product(self, product_id):
        """Delete product from inventory"""
        try:
            self.cursor.execute("DELETE FROM products WHERE id=%s", (product_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting product: {e}")
            return False

    def update_product_stock(self, product_id, quantity_change):
        """Update product stock"""
        try:
            self.cursor.execute(
                "UPDATE products SET stock = stock + %s WHERE id = %s AND stock + %s >= 0",
                (quantity_change, product_id, quantity_change)
            )
            if self.cursor.rowcount == 0:
                return False
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error updating stock: {e}")
            return False

    def get_low_stock_products(self, threshold=10):
        """Get products with stock below threshold"""
        try:
            self.cursor.execute("""
                SELECT id, name, stock, category
                FROM products
                WHERE stock <= %s 
                ORDER BY stock ASC
            """, (threshold,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error getting low stock: {e}")
            return []

    # ==================================================
    # SALES / POS
    # ==================================================
    def record_sale(self, transaction_id, cart_items, total_amount, cash_received, change_amount, user_id=None):
        """Record a complete sale transaction using YOUR database structure"""
        try:
            # Start transaction
            self.cursor.execute("START TRANSACTION")

            # Convert all values to float
            total_amount_float = float(total_amount)
            cash_received_float = float(cash_received)
            change_amount_float = float(change_amount)

            # Insert sale record into YOUR sales table structure
            self.cursor.execute(
                """INSERT INTO sales (transaction_id, total_amount, cash_received, change_amount, user_id, sale_time) 
                   VALUES (%s, %s, %s, %s, %s, NOW())""",
                (transaction_id, total_amount_float, cash_received_float, change_amount_float, user_id)
            )
            sale_id = self.cursor.lastrowid

            # Create items summary string (for your existing column)
            items_summary = ", ".join([f"{item['name']} ({item['qty']})" for item in cart_items])

            # Update the items_summary column
            self.cursor.execute(
                "UPDATE sales SET items_summary = %s WHERE sale_id = %s",
                (items_summary, sale_id)
            )

            # Insert sale items into sale_items table
            for item in cart_items:
                # Convert prices to float
                unit_price_float = float(item["price"])
                subtotal_float = float(item["subtotal"])

                # Insert sale item with ALL required columns
                self.cursor.execute(
                    """INSERT INTO sale_items (sale_id, product_id, product_name, qty, unit_price, subtotal) 
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (sale_id, item["product_id"], item["name"], item["qty"], unit_price_float, subtotal_float)
                )

                # Update product stock
                self.cursor.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s AND stock >= %s",
                    (item["qty"], item["product_id"], item["qty"])
                )

                if self.cursor.rowcount == 0:
                    raise Exception(f"Insufficient stock for product ID {item['product_id']}")

            # Commit transaction
            self.conn.commit()
            print(f"✓ Sale recorded successfully: {transaction_id}")
            return sale_id

        except Exception as e:
            # Rollback on error
            self.conn.rollback()
            print(f"Error recording sale: {e}")
            print(f"Transaction ID: {transaction_id}")
            print(f"Error details: {str(e)}")
            return None

    def get_sales_today(self):
        """Get today's sales total"""
        try:
            self.cursor.execute("""
                SELECT IFNULL(SUM(total_amount), 0) 
                FROM sales 
                WHERE DATE(sale_time) = CURDATE()
            """)
            result = self.cursor.fetchone()[0]
            return float(result) if result else 0.0
        except Exception as e:
            print(f"Error getting today's sales: {e}")
            return 0.0

    def get_sales_this_month(self):
        """Get this month's sales total"""
        try:
            self.cursor.execute("""
                SELECT IFNULL(SUM(total_amount), 0) 
                FROM sales 
                WHERE MONTH(sale_time) = MONTH(CURDATE()) 
                  AND YEAR(sale_time) = YEAR(CURDATE())
            """)
            result = self.cursor.fetchone()[0]
            return float(result) if result else 0.0
        except Exception as e:
            print(f"Error getting monthly sales: {e}")
            return 0.0

    # ==================================================
    # REPORTS
    # ==================================================
    def get_top_selling_products(self, limit=5):
        """Get top selling products by quantity"""
        try:
            self.cursor.execute("""
                SELECT product_name, SUM(qty) as total_sold, SUM(subtotal) as total_revenue
                FROM sale_items 
                GROUP BY product_name
                ORDER BY total_sold DESC
                LIMIT %s
            """, (limit,))
            results = self.cursor.fetchall()
            # Convert Decimal to float
            return [(name, int(total_sold), float(total_revenue)) for name, total_sold, total_revenue in results]
        except Exception as e:
            print(f"Error getting top products: {e}")
            return []

    def get_recent_sales(self, limit=10):
        """Get recent sales transactions"""
        try:
            self.cursor.execute("""
                SELECT s.transaction_id, s.total_amount, s.sale_time, u.username, s.items_summary
                FROM sales s
                LEFT JOIN users u ON s.user_id = u.user_id
                ORDER BY s.sale_time DESC
                LIMIT %s
            """, (limit,))
            results = self.cursor.fetchall()
            # Convert Decimal to float
            return [(txn_id, float(total), sale_time, username, items_summary)
                    for txn_id, total, sale_time, username, items_summary in results]
        except Exception as e:
            print(f"Error getting recent sales: {e}")
            return []

    def get_sales_by_category(self):
        """Get sales breakdown by category"""
        try:
            self.cursor.execute("""
                SELECT p.category, 
                       COUNT(DISTINCT s.sale_id) as transaction_count,
                       SUM(si.qty) as total_quantity,
                       SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN products p ON si.product_id = p.id
                JOIN sales s ON si.sale_id = s.sale_id
                GROUP BY p.category
                ORDER BY total_revenue DESC
            """)
            results = self.cursor.fetchall()
            # Convert Decimal to float
            return [(category, int(trans_count), int(total_qty), float(total_rev))
                    for category, trans_count, total_qty, total_rev in results]
        except Exception as e:
            print(f"Error getting category sales: {e}")
            return []

    def get_daily_sales_summary(self, days=7):
        """Get daily sales for the last N days"""
        try:
            self.cursor.execute("""
                SELECT DATE(sale_time) as sale_date,
                       COUNT(DISTINCT sale_id) as transaction_count,
                       SUM(total_amount) as daily_total
                FROM sales
                WHERE sale_time >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                GROUP BY DATE(sale_time)
                ORDER BY sale_date DESC
            """, (days,))
            results = self.cursor.fetchall()
            # Convert Decimal to float
            return [(sale_date, int(trans_count), float(daily_total))
                    for sale_date, trans_count, daily_total in results]
        except Exception as e:
            print(f"Error getting daily summary: {e}")
            return []

    # ==================================================
    # UTILITY METHODS
    # ==================================================
    def search_products(self, search_term):
        """Search products by name or category"""
        try:
            search_pattern = f"%{search_term}%"
            self.cursor.execute("""
                SELECT id, name, category, price, stock, expiry_date
                FROM products
                WHERE name LIKE %s OR category LIKE %s
                ORDER BY name
            """, (search_pattern, search_pattern))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error searching products: {e}")
            return []

    def get_categories(self):
        """Get all unique product categories"""
        try:
            self.cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL ORDER BY category")
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error getting categories: {e}")
            return []

    def get_detailed_sales_today(self):
        """Get detailed sales breakdown for today"""
        try:
            self.cursor.execute("""
                SELECT s.transaction_id, s.total_amount, s.sale_time, u.username,
                       GROUP_CONCAT(CONCAT(si.qty, 'x ', si.product_name) ORDER BY si.product_name SEPARATOR ', ') as items
                FROM sales s
                LEFT JOIN users u ON s.user_id = u.user_id
                LEFT JOIN sale_items si ON s.sale_id = si.sale_id
                WHERE DATE(s.sale_time) = CURDATE()
                GROUP BY s.sale_id, s.transaction_id, s.total_amount, s.sale_time, u.username
                ORDER BY s.sale_time DESC
            """)
            results = self.cursor.fetchall()
            return [(txn_id, float(total), sale_time, username, items)
                    for txn_id, total, sale_time, username, items in results]
        except Exception as e:
            print(f"Error getting detailed sales: {e}")
            return []

    def get_detailed_low_stock(self, threshold=10):
        """Get detailed low stock information"""
        try:
            self.cursor.execute("""
                SELECT id, name, category, stock, price, 
                       (stock * price) as stock_value,
                       expiry_date
                FROM products
                WHERE stock <= %s 
                ORDER BY stock ASC, category, name
            """, (threshold,))
            results = self.cursor.fetchall()
            return [(id, name, category, stock, float(price), float(stock_value), expiry_date)
                    for id, name, category, stock, price, stock_value, expiry_date in results]
        except Exception as e:
            print(f"Error getting detailed low stock: {e}")
            return []

    def calculate_inventory_value(self):
        """Calculate total value of all inventory"""
        try:
            self.cursor.execute("""
                SELECT SUM(stock * price) as total_value
                FROM products
                WHERE stock > 0
            """)
            result = self.cursor.fetchone()[0]
            return float(result) if result else 0.0
        except Exception as e:
            print(f"Error calculating inventory value: {e}")
            return 0.0

    def get_inventory_breakdown(self):
        """Get inventory breakdown by category"""
        try:
            self.cursor.execute("""
                SELECT 
                    category,
                    COUNT(*) as item_count,
                    SUM(stock) as total_stock,
                    SUM(stock * price) as category_value
                FROM products
                WHERE stock > 0
                GROUP BY category
                ORDER BY category_value DESC
            """)
            results = self.cursor.fetchall()
            return [(category, int(item_count), int(total_stock), float(category_value))
                    for category, item_count, total_stock, category_value in results]
        except Exception as e:
            print(f"Error getting inventory breakdown: {e}")
            return []

    def close(self):
        """Close database connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
            print("✓ Database connection closed")
        except Exception as e:
            print(f"Error closing connection: {e}")



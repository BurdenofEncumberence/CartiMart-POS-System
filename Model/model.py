import bcrypt
import mysql.connector
from mysql.connector import errorcode
# In Model/model.py, add this import at the top
# In Model/model.py - UPDATED IMPORT SECTION:

import os
import sys

# DEBUG: Print current directory and check for file
current_dir = os.path.dirname(os.path.abspath(__file__))
print(f"\n=== DEBUG: PDF Import Debug ===")
print(f"Current directory: {current_dir}")
print(f"Looking for pdf_report_generator.py in: {current_dir}")

# List all files in current directory
print(f"Files in directory:")
for f in os.listdir(current_dir):
    if 'pdf' in f.lower():
        print(f"  - {f}")

# Add current directory to Python path if not already
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)
    print(f"Added {current_dir} to sys.path")

try:
    # Try absolute import
    import pdf_report_generator

    print(f"✓ Successfully imported pdf_report_generator module")

    # Get the functions from the module
    generate_daily_report_pdf = pdf_report_generator.generate_daily_report_pdf
    generate_monthly_report_pdf = pdf_report_generator.generate_monthly_report_pdf
    generate_yearly_report_pdf = pdf_report_generator.generate_yearly_report_pdf

    PDF_REPORT_AVAILABLE = True
    print("✓ PDF report generator functions loaded successfully")

except ImportError as e:
    PDF_REPORT_AVAILABLE = False
    print(f"✗ Failed to import PDF generator: {e}")
    print(f"Full error: {e.__class__.__name__}: {e}")

    # Check if the file exists
    pdf_file = os.path.join(current_dir, "pdf_report_generator.py")
    if os.path.exists(pdf_file):
        print(f"✓ File exists at: {pdf_file}")
        print(f"File size: {os.path.getsize(pdf_file)} bytes")
    else:
        print(f"✗ File DOES NOT exist at: {pdf_file}")
        print("Please make sure pdf_report_generator.py is in the same directory as model.py")


    # Create dummy functions
    def generate_daily_report_pdf(model, date):
        raise ImportError(f"PDF reports unavailable: {e}")


    def generate_monthly_report_pdf(model, year, month):
        raise ImportError(f"PDF reports unavailable: {e}")


    def generate_yearly_report_pdf(model, year):
        raise ImportError(f"PDF reports unavailable: {e}")

except Exception as e:
    PDF_REPORT_AVAILABLE = False
    print(f"✗ Unexpected error importing PDF generator: {e}")


    # Create dummy functions
    def generate_daily_report_pdf(model, date):
        raise ImportError(f"PDF reports unavailable: {e}")


    def generate_monthly_report_pdf(model, year, month):
        raise ImportError(f"PDF reports unavailable: {e}")


    def generate_yearly_report_pdf(model, year):
        raise ImportError(f"PDF reports unavailable: {e}")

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

        # First initialize database
        self.initialize_database()

        # Then connect and setup tables
        self.connect_db()
        self.setup_tables()

    # ==================================================
    # DATABASE INITIALIZATION
    # ==================================================
    def initialize_database(self):
        """Create database and basic structure if needed"""
        try:
            # First connect without database to check/create it
            temp_config = self.db_config.copy()
            temp_config.pop('database', None)

            conn = mysql.connector.connect(**temp_config)
            cursor = conn.cursor()

            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_config['database']} "
                           f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✓ Database '{self.db_config['database']}' ready")

            cursor.close()
            conn.close()
            return True

        except mysql.connector.Error as err:
            if err.errno == errorcode.ER_BAD_DB_ERROR:
                print("❌ Database doesn't exist and couldn't be created")
            else:
                print(f"❌ Database initialization error: {err}")
            return False

    # ==================================================
    # DATABASE CONNECTION
    # ==================================================
    def connect_db(self):
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cursor = self.conn.cursor()
            print("✓ Database connected successfully")
            return True
        except mysql.connector.Error as err:
            print(f"✗ Database connection error: {err}")
            return False

    def setup_tables(self):
        """Create all required tables if they don't exist"""
        try:
            # Create users table FIRST (needed for foreign keys)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL DEFAULT 'Cashier',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print("✓ Users table created/verified")

            # Create products table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    category VARCHAR(100),
                    price DECIMAL(10,2) NOT NULL DEFAULT 0,
                    stock INT NOT NULL DEFAULT 0,
                    expiry_date DATE NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print("✓ Products table created/verified")

            # Create sales table (with all columns)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    sale_id INT AUTO_INCREMENT PRIMARY KEY,
                    transaction_id VARCHAR(100) NOT NULL UNIQUE,
                    total_amount DECIMAL(10,2) NOT NULL,
                    cash_received DECIMAL(10,2) DEFAULT 0,
                    change_amount DECIMAL(10,2) DEFAULT 0,
                    user_id INT DEFAULT NULL,
                    sale_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_sale_time (sale_time),
                    INDEX idx_transaction (transaction_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print("✓ Sales table created/verified")

            # Create sale_items table (with all columns)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    sale_id INT,
                    product_id INT DEFAULT NULL,
                    product_name VARCHAR(255),
                    qty INT,
                    unit_price DECIMAL(10,2) DEFAULT 0,
                    subtotal DECIMAL(10,2) DEFAULT 0,
                    INDEX idx_sale (sale_id),
                    INDEX idx_product (product_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print("✓ Sale items table created/verified")

            # Create transactions table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    transaction_id VARCHAR(100) NOT NULL UNIQUE,
                    total_amount DECIMAL(10,2) NOT NULL,
                    cash_received DECIMAL(10,2) NOT NULL,
                    change_amount DECIMAL(10,2) NOT NULL,
                    items TEXT,
                    user_id INT NULL,
                    date_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_date_time (date_time)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print("✓ Transactions table created/verified")

            # Add foreign keys AFTER all tables exist
            self.add_foreign_keys()

            # Ensure users exist
            self.seed_users()

            self.conn.commit()
            print("✓ Database setup completed successfully")
            return True

        except Exception as e:
            print(f"❌ Database setup error: {e}")
            self.conn.rollback()
            return False

    def add_foreign_keys(self):
        """Add foreign key constraints after tables are created"""
        try:
            # Check and add foreign key for sale_items.sale_id
            self.cursor.execute("""
                SELECT CONSTRAINT_NAME 
                FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
                WHERE TABLE_NAME = 'sale_items' 
                AND COLUMN_NAME = 'sale_id' 
                AND CONSTRAINT_NAME != 'PRIMARY'
            """)
            if not self.cursor.fetchone():
                self.cursor.execute("""
                    ALTER TABLE sale_items 
                    ADD CONSTRAINT fk_sale_items_sales 
                    FOREIGN KEY (sale_id) REFERENCES sales(sale_id) 
                    ON DELETE CASCADE
                """)
                print("✓ Added foreign key: sale_items.sale_id → sales.sale_id")

        except Exception as e:
            print(f"Note: Could not add foreign key (may already exist): {e}")

    def add_missing_columns(self):
        """Add missing columns to existing tables - now safe because tables exist"""
        columns_to_add = [
            ("sales", "cash_received", "DECIMAL(10,2) DEFAULT 0"),
            ("sales", "change_amount", "DECIMAL(10,2) DEFAULT 0"),
            ("sales", "user_id", "INT DEFAULT NULL"),
            ("sale_items", "product_id", "INT DEFAULT NULL"),
            ("sale_items", "unit_price", "DECIMAL(10,2) DEFAULT 0"),
            ("sale_items", "subtotal", "DECIMAL(10,2) DEFAULT 0"),
        ]

        for table, column, definition in columns_to_add:
            try:
                self.cursor.execute(f"SHOW COLUMNS FROM {table} LIKE '{column}'")
                if not self.cursor.fetchone():
                    self.cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
                    print(f"✓ Added column: {table}.{column}")
            except Exception as e:
                # Table might not exist yet, that's OK - will be created in setup_tables
                pass

    def seed_users(self):
        """Ensure default users exist with HASHED passwords"""
        users = [
            ("Owner", "Noredefense", "Owner"),
            ("Cashier", "Noredefense1", "Cashier")
        ]

        for username, password, role in users:
            try:
                self.cursor.execute("SELECT username FROM users WHERE username=%s", (username,))
                if not self.cursor.fetchone():
                    # 1. Hash the password
                    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

                    # 2. Store the hashed password (decode to string for database storage)
                    self.cursor.execute(
                        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                        (username, hashed_pw.decode('utf-8'), role)
                    )
                    print(f"✓ User '{username}' created")
            except Exception as e:
                print(f"Note seeding user {username}: {e}")

    # ==================================================
    # USERS - CRUD
    # ==================================================
    def get_user_by_credentials(self, username, password):
        """Get user by username and verify password hash"""
        try:
            # 1. Get user by username only (fetch stored password hash)
            self.cursor.execute(
                "SELECT user_id, username, password, role FROM users WHERE username=%s",
                (username,)
            )
            user_data = self.cursor.fetchone()

            if user_data:
                db_id, db_user, db_pass_hash, db_role = user_data

                # 2. Verify password using bcrypt
                if bcrypt.checkpw(password.encode('utf-8'), db_pass_hash.encode('utf-8')):
                    return (db_id, db_user, db_role)  # Return only what main.py expects

            return None
        except Exception as e:
            print(f"Database error getting user: {e}")
            return None

    # ==================================================
    # PRODUCTS - CRUD
    # ==================================================
    def get_all_products(self):
        """Get all products"""
        try:
            self.cursor.execute("SELECT id, name, category, price, stock, expiry_date FROM products")
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting products: {e}")
            return []

    def get_product_by_id(self, product_id):
        """Get product by ID"""
        try:
            self.cursor.execute(
                "SELECT id, name, category, price, stock, expiry_date FROM products WHERE id = %s",
                (product_id,)
            )
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Database error getting product: {e}")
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
            print(f"Database error getting product by name: {e}")
            return None

    def add_product(self, name, category, price, stock, expiry=None):
        """Add new product"""
        try:
            self.cursor.execute(
                """INSERT INTO products (name, category, price, stock, expiry_date) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (name, category, price, stock, expiry)
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            print(f"Database error adding product: {e}")
            self.conn.rollback()
            return None

    def update_product(self, product_id, name, category, price, stock, expiry=None):
        """Update product"""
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
            print(f"Database error updating product: {e}")
            self.conn.rollback()
            return False

    def delete_product(self, product_id):
        """Delete product"""
        try:
            self.cursor.execute("DELETE FROM products WHERE id=%s", (product_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Database error deleting product: {e}")
            self.conn.rollback()
            return False

    def update_product_stock(self, product_id, quantity_change):
        """Update product stock quantity"""
        try:
            self.cursor.execute(
                "UPDATE products SET stock = stock + %s WHERE id = %s",
                (quantity_change, product_id)
            )
            self.conn.commit()
            return self.cursor.rowcount > 0
        except Exception as e:
            print(f"Database error updating stock: {e}")
            self.conn.rollback()
            return False

    def search_products(self, search_term):
        """Search products by name or category"""
        try:
            search_pattern = f"%{search_term}%"
            self.cursor.execute("""
                SELECT id, name, category, price, stock, expiry_date
                FROM products
                WHERE name LIKE %s OR category LIKE %s
            """, (search_pattern, search_pattern))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error searching products: {e}")
            return []

    def get_categories(self):
        """Get all unique categories"""
        try:
            self.cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL")
            return [row[0] for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Database error getting categories: {e}")
            return []

    # ==================================================
    # SALES - CRUD
    # ==================================================
    def record_sale(self, transaction_id, cart_items, total_amount, cash_received, change_amount, user_id=None):
        """Record a sale transaction"""
        try:
            self.cursor.execute("START TRANSACTION")

            # Insert into sales
            self.cursor.execute(
                """INSERT INTO sales (transaction_id, total_amount, cash_received, change_amount, user_id, sale_time) 
                   VALUES (%s, %s, %s, %s, %s, NOW())""",
                (transaction_id, total_amount, cash_received, change_amount, user_id)
            )
            sale_id = self.cursor.lastrowid

            # Insert sale items
            for item in cart_items:
                self.cursor.execute(
                    """INSERT INTO sale_items (sale_id, product_id, product_name, qty, unit_price, subtotal) 
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (sale_id, item["product_id"], item["name"], item["qty"], item["price"], item["subtotal"])
                )

                # Update stock
                self.cursor.execute(
                    "UPDATE products SET stock = stock - %s WHERE id = %s",
                    (item["qty"], item["product_id"])
                )

            # Also insert into transactions table
            items_summary = ", ".join([f"{item['name']} ({item['qty']})" for item in cart_items])
            self.cursor.execute(
                """INSERT INTO transactions (transaction_id, total_amount, cash_received, change_amount, items, user_id) 
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (transaction_id, total_amount, cash_received, change_amount, items_summary, user_id)
            )

            self.conn.commit()
            print(f"✓ Sale recorded: {transaction_id}")
            return sale_id
        except Exception as e:
            self.conn.rollback()
            print(f"Database error recording sale: {e}")
            return None

    def get_sales_by_date_range(self, start_date, end_date):
        """Get sales within date range with item details"""
        try:
            self.cursor.execute("""
                SELECT 
                    s.sale_id,
                    s.transaction_id,
                    s.total_amount,
                    s.sale_time,
                    s.cash_received,
                    s.change_amount,
                    COALESCE(u.username, 'Unknown') as username,
                    GROUP_CONCAT(
                        CONCAT(si.product_name, ' (x', si.qty, ')')
                        ORDER BY si.id
                        SEPARATOR ', '
                    ) as items_summary
                FROM sales s
                LEFT JOIN users u ON s.user_id = u.user_id
                LEFT JOIN sale_items si ON s.sale_id = si.sale_id
                WHERE DATE(s.sale_time) BETWEEN %s AND %s
                GROUP BY s.sale_id, s.transaction_id, s.total_amount, s.sale_time, 
                         s.cash_received, s.change_amount, u.username
                ORDER BY s.sale_time DESC
            """, (start_date, end_date))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting sales by date: {e}")
            return []

    def get_sale_items_by_sale_id(self, sale_id):
        """Get items for a specific sale"""
        try:
            self.cursor.execute("""
                SELECT product_name, qty, unit_price, subtotal
                FROM sale_items
                WHERE sale_id = %s
            """, (sale_id,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting sale items: {e}")
            return []

    # ==================================================
    # RAW DATA FETCHING (NO BUSINESS LOGIC)
    # ==================================================
    def get_raw_sales_by_date(self, date):
        """Get raw sales data for specific date"""
        try:
            self.cursor.execute("""
                SELECT total_amount, sale_time, transaction_id
                FROM sales
                WHERE DATE(sale_time) = %s
            """, (date,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting raw sales: {e}")
            return []

    def get_raw_products_by_stock_level(self, max_stock=None, min_stock=None):
        """Get products by stock level"""
        try:
            query = "SELECT id, name, category, price, stock, expiry_date FROM products"
            conditions = []
            params = []

            if max_stock is not None:
                conditions.append("stock <= %s")
                params.append(max_stock)

            if min_stock is not None:
                conditions.append("stock >= %s")
                params.append(min_stock)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY stock ASC"
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting products by stock: {e}")
            return []

    def get_raw_daily_sales_summary(self, days):
        """Get raw daily sales summary"""
        try:
            self.cursor.execute("""
                SELECT DATE(sale_time) as sale_date,
                       COUNT(sale_id) as transaction_count,
                       SUM(total_amount) as daily_total
                FROM sales
                WHERE sale_time >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                GROUP BY DATE(sale_time)
                ORDER BY sale_date DESC
            """, (days,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting daily summary: {e}")
            return []

    def get_raw_top_selling_products(self, limit=10, start_date=None, end_date=None):
        """Get raw top_selling products data"""
        try:
            if start_date and end_date:
                self.cursor.execute("""
                    SELECT product_name, SUM(qty) as total_sold, SUM(subtotal) as total_revenue
                    FROM sale_items si
                    JOIN sales s ON si.sale_id = s.sale_id
                    WHERE DATE(s.sale_time) BETWEEN %s AND %s
                    GROUP BY product_name
                    ORDER BY total_sold DESC
                    LIMIT %s
                """, (start_date, end_date, limit))
            else:
                self.cursor.execute("""
                    SELECT product_name, SUM(qty) as total_sold, SUM(subtotal) as total_revenue
                    FROM sale_items
                    GROUP BY product_name
                    ORDER BY total_sold DESC
                    LIMIT %s
                """, (limit,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting top products: {e}")
            return []

    def get_raw_sales_by_category(self, start_date=None, end_date=None):
        """Get raw sales data by category"""
        try:
            if start_date and end_date:
                self.cursor.execute("""
                    SELECT p.category, 
                           COUNT(DISTINCT s.sale_id) as transaction_count,
                           SUM(si.qty) as total_quantity,
                           SUM(si.subtotal) as total_revenue
                    FROM sale_items si
                    JOIN products p ON si.product_id = p.id
                    JOIN sales s ON si.sale_id = s.sale_id
                    WHERE DATE(s.sale_time) BETWEEN %s AND %s
                    GROUP BY p.category
                    ORDER BY total_revenue DESC
                """, (start_date, end_date))
            else:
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
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting category sales: {e}")
            return []

    def get_raw_inventory_value(self):
        """Get raw inventory value data"""
        try:
            self.cursor.execute("""
                SELECT category, 
                       COUNT(*) as item_count,
                       SUM(stock) as total_stock,
                       SUM(price * stock) as category_value
                FROM products
                WHERE stock > 0
                GROUP BY category
                ORDER BY category_value DESC
            """)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Database error getting inventory value: {e}")
            return []

        # In Model/model.py inside TodoModel class

    def get_sales_report(self, mode="Daily"):
        """Fetch sales data grouped by period"""
        try:
            query = ""
            if mode == "Daily":
                # Group by YYYY-MM-DD
                query = """
                        SELECT DATE_FORMAT(date_time, '%Y-%m-%d') as period, 
                               COUNT(*) as total_txns, 
                               SUM(total_amount) as total_sales
                        FROM transactions 
                        GROUP BY period 
                        ORDER BY period DESC
                    """
            elif mode == "Monthly":
                # Group by YYYY-MM
                query = """
                        SELECT DATE_FORMAT(date_time, '%Y-%m') as period, 
                               COUNT(*) as total_txns, 
                               SUM(total_amount) as total_sales
                        FROM transactions 
                        GROUP BY period 
                        ORDER BY period DESC
                    """
            elif mode == "Yearly":
                # Group by YYYY
                query = """
                        SELECT DATE_FORMAT(date_time, '%Y') as period, 
                               COUNT(*) as total_txns, 
                               SUM(total_amount) as total_sales
                        FROM transactions 
                        GROUP BY period 
                        ORDER BY period DESC
                    """

            return self.execute_query(query)
        except Exception as e:
            print(f"Error generating report: {e}")
            return []

    def generate_daily_report_pdf(self, date):
        """Generate daily PDF report"""
        if not PDF_REPORT_AVAILABLE:
            raise ImportError("PDF report generator not available. Install fpdf and matplotlib.")
        return generate_daily_report_pdf(self, date)

    def generate_monthly_report_pdf(self, year, month):
        """Generate monthly PDF report"""
        if not PDF_REPORT_AVAILABLE:
            raise ImportError("PDF report generator not available. Install fpdf and matplotlib.")
        return generate_monthly_report_pdf(self, year, month)

    def generate_yearly_report_pdf(self, year):
        """Generate yearly PDF report"""
        if not PDF_REPORT_AVAILABLE:
            raise ImportError("PDF report generator not available. Install fpdf and matplotlib.")
        return generate_yearly_report_pdf(self, year)
    # ==================================================
    # UTILITY
    # ==================================================
    def execute_query(self, query, params=None):
        """Execute a raw SQL query"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            if query.strip().upper().startswith("SELECT"):
                return self.cursor.fetchall()
            else:
                self.conn.commit()
                return self.cursor.rowcount
        except Exception as e:
            print(f"Database query error: {e}")
            return None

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


# Quick test if run directly
if __name__ == "__main__":
    print("Testing database connection...")
    model = TodoModel()

    # Test if tables were created
    model.cursor.execute("SHOW TABLES")
    tables = model.cursor.fetchall()
    print(f"Tables in database: {tables}")

    # Test if users exist
    model.cursor.execute("SELECT COUNT(*) FROM users")
    user_count = model.cursor.fetchone()[0]
    print(f"Number of users: {user_count}")

    model.close()
    print("Test completed!")
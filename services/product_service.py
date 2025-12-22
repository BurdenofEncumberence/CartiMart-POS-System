"""
Product Service - Orchestrates product business operations
FIXED VERSION - Handles negative stock properly
"""

from Model.product import Product
from repositories.database_repository import DatabaseRepository


class ProductService:
    """Service for product-related business operations"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def fix_negative_stock_in_database(self):
        """Fix any negative stock values in database - SAFETY METHOD"""
        try:
            print("\n=== CHECKING FOR NEGATIVE STOCK ===")
            all_products = self.repository.get_all_products()
            fixed_count = 0

            for product_data in all_products:
                product_id = product_data[0]
                stock = product_data[4]

                if stock < 0:
                    print(f"  Found negative stock: Product {product_id} has {stock} units")
                    # Reset to 0
                    self.repository.update_product_stock(product_id, abs(stock))
                    fixed_count += 1
                    print(f"  ✓ Reset to 0")

            if fixed_count > 0:
                print(f"✓ Fixed {fixed_count} products with negative stock")
            else:
                print("✓ No negative stock found")

            return fixed_count

        except Exception as e:
            print(f"Error fixing negative stock: {e}")
            return 0

    def get_product(self, product_id) -> Product:
        """Get product with business logic"""
        raw_product = self.repository.get_product_by_id(product_id)
        if not raw_product:
            return None

        # FIX: Handle negative stock gracefully
        stock = max(0, raw_product[4])  # Ensure stock is never negative

        return Product(
            product_id=raw_product[0],
            name=raw_product[1],
            price=float(raw_product[3]),
            stock=stock,
            category=raw_product[2],
            expiry_date=raw_product[5]
        )

    def get_all_products(self) -> list[Product]:
        """Get all products as domain objects - FIXED"""
        raw_products = self.repository.get_all_products()
        products = []

        for raw in raw_products:
            try:
                # FIX: Handle negative stock gracefully
                stock = max(0, raw[4])  # Ensure stock is never negative

                product = Product(
                    product_id=raw[0],
                    name=raw[1],
                    price=float(raw[3]),
                    stock=stock,
                    category=raw[2],
                    expiry_date=raw[5]
                )
                products.append(product)
            except ValueError as e:
                # Skip products with invalid data but log the error
                print(f"Warning: Skipping product {raw[0]}: {e}")
                continue

        return products

    def create_product(self, name, category, price, stock, expiry=None):
        """Create new product with validation"""
        if price <= 0:
            raise ValueError("Price must be positive")
        if stock < 0:
            raise ValueError("Stock cannot be negative")

        # Save to repository
        product_id = self.repository.save_product(
            name=name,
            category=category,
            price=price,
            stock=stock,
            expiry=expiry
        )

        return Product(
            product_id=product_id,
            name=name,
            price=price,
            stock=stock,
            category=category,
            expiry_date=expiry
        )

    def update_product(self, product_id, name, category, price, stock, expiry=None):
        """Update existing product"""
        # Validate
        if price <= 0:
            raise ValueError("Price must be positive")
        if stock < 0:
            raise ValueError("Stock cannot be negative")

        # Update in repository
        success = self.repository.update_product(
            product_id=product_id,
            name=name,
            category=category,
            price=price,
            stock=stock,
            expiry=expiry
        )

        if success:
            return Product(
                product_id=product_id,
                name=name,
                price=price,
                stock=stock,
                category=category,
                expiry_date=expiry
            )
        return None

    def update_product_stock(self, product_id, quantity_change):
        """Update product stock - FIXED to handle checkout properly"""
        try:
            print(f"\n=== UPDATING STOCK ===")
            print(f"Product ID: {product_id}")
            print(f"Quantity change: {quantity_change}")

            # Get current product
            product = self.get_product(product_id)
            if not product:
                print(f"✗ Product {product_id} not found!")
                raise ValueError(f"Product {product_id} not found")

            print(f"Current stock: {product.stock}")

            # Calculate new stock
            new_stock = product.stock + quantity_change
            print(f"New stock will be: {new_stock}")

            # Validate - FIXED: Allow going to 0, just not negative
            if new_stock < 0:
                print(f"✗ Would result in negative stock!")
                raise ValueError(f"Insufficient stock for {product.name}. Available: {product.stock}, Requested: {abs(quantity_change)}")

            # Update in database
            print(f"Calling repository.update_product_stock({product_id}, {quantity_change})")
            success = self.repository.update_product_stock(product_id, quantity_change)

            if success:
                # Update local product object
                product.stock = new_stock
                print(f"✓ Stock updated successfully: {product.name} now has {product.stock} units")
                return product
            else:
                print(f"✗ Repository update failed")
                return None

        except Exception as e:
            print(f"✗ Error in update_product_stock: {e}")
            raise

    def delete_product(self, product_id):
        """Delete product"""
        return self.repository.delete_product(product_id)

    def search_products(self, search_term):
        """Search products"""
        raw_products = self.repository.search_products(search_term)
        products = []

        for raw in raw_products:
            try:
                # FIX: Handle negative stock gracefully
                stock = max(0, raw[4])

                product = Product(
                    product_id=raw[0],
                    name=raw[1],
                    price=float(raw[3]),
                    stock=stock,
                    category=raw[2],
                    expiry_date=raw[5]
                )
                products.append(product)
            except ValueError as e:
                print(f"Warning: Skipping product in search results: {e}")
                continue

        return products
"""
Product Service - Orchestrates product business operations
Handles product validation, stock management, and business logic
"""

from Model.product import Product
from repositories.database_repository import DatabaseRepository


class ProductService:
    """Service for product-related business operations"""

    def __init__(self, repository: DatabaseRepository):
        """
        Initialize ProductService with database repository

        Args:
            repository: Database repository for data persistence
        """
        self.repository = repository

    def fix_negative_stock_in_database(self):
        """
        Fix any negative stock values in database

        Returns:
            int: Number of products with negative stock that were fixed
        """
        try:
            all_products = self.repository.get_all_products()
            fixed_count = 0

            for product_data in all_products:
                product_id = product_data[0]
                stock = product_data[4]

                if stock < 0:
                    # Reset negative stock to 0
                    self.repository.update_product_stock(product_id, abs(stock))
                    fixed_count += 1

            return fixed_count

        except Exception as e:
            print(f"Error fixing negative stock: {e}")
            return 0

    def get_product(self, product_id) -> Product:
        """
        Get product by ID with business logic

        Args:
            product_id: ID of the product to retrieve

        Returns:
            Product: Product domain object, or None if not found
        """
        raw_product = self.repository.get_product_by_id(product_id)
        if not raw_product:
            return None

        # Ensure stock is never negative
        stock = max(0, raw_product[4])

        return Product(
            product_id=raw_product[0],
            name=raw_product[1],
            price=float(raw_product[3]),
            stock=stock,
            category=raw_product[2],
            expiry_date=raw_product[5]
        )

    def get_all_products(self) -> list[Product]:
        """
        Get all products as domain objects

        Returns:
            list[Product]: List of all product domain objects
        """
        raw_products = self.repository.get_all_products()
        products = []

        for raw in raw_products:
            try:
                # Ensure stock is never negative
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
                # Skip products with invalid data
                print(f"Warning: Skipping product {raw[0]}: {e}")
                continue

        return products

    def create_product(self, name, category, price, stock, expiry=None):
        """
        Create new product with validation

        Args:
            name: Product name
            category: Product category
            price: Product price (must be positive)
            stock: Initial stock quantity (cannot be negative)
            expiry: Expiry date (optional)

        Returns:
            Product: Created product domain object

        Raises:
            ValueError: If validation fails
        """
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
        """
        Update existing product

        Args:
            product_id: ID of product to update
            name: New product name
            category: New product category
            price: New price (must be positive)
            stock: New stock quantity (cannot be negative)
            expiry: New expiry date (optional)

        Returns:
            Product: Updated product domain object, or None if update failed

        Raises:
            ValueError: If validation fails
        """
        # Validate inputs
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
        """
        Update product stock quantity

        Args:
            product_id: ID of product to update
            quantity_change: Quantity to add (positive) or subtract (negative)

        Returns:
            Product: Updated product domain object

        Raises:
            ValueError: If product not found or insufficient stock
        """
        try:
            # Get current product
            product = self.get_product(product_id)
            if not product:
                raise ValueError(f"Product {product_id} not found")

            # Calculate new stock
            new_stock = product.stock + quantity_change

            # Validate - allow going to 0, but not negative
            if new_stock < 0:
                raise ValueError(
                    f"Insufficient stock for {product.name}. "
                    f"Available: {product.stock}, Requested: {abs(quantity_change)}"
                )

            # Update in database
            success = self.repository.update_product_stock(product_id, quantity_change)

            if success:
                # Update local product object
                product.stock = new_stock
                return product
            else:
                return None

        except Exception as e:
            print(f"Error updating product stock: {e}")
            raise

    def delete_product(self, product_id):
        """
        Delete product from inventory

        Args:
            product_id: ID of product to delete

        Returns:
            bool: True if deletion successful, False otherwise
        """
        return self.repository.delete_product(product_id)

    def search_products(self, search_term):
        """
        Search products by name or category

        Args:
            search_term: Term to search for in product names or categories

        Returns:
            list[Product]: List of matching product domain objects
        """
        raw_products = self.repository.search_products(search_term)
        products = []

        for raw in raw_products:
            try:
                # Ensure stock is never negative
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
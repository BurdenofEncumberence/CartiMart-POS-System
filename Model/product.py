"""
Product Domain Model - Contains business logic for products
"""


class Product:
    """Domain model for products with business logic"""

    def __init__(self, product_id, name, price, stock, category=None, expiry_date=None):

        if price < 0:
            raise ValueError("Price cannot be negative")
        if stock < 0:
            raise ValueError("Stock cannot be negative")

        self.id = product_id
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category
        self.expiry_date = expiry_date

    # BUSINESS LOGIC METHODS
    def can_sell(self, quantity):
        """
        Check if product can be sold in given quantity

        Args:
            quantity: Quantity to sell

        Returns:
            Boolean indicating if sale is possible
        """
        return self.stock >= quantity and quantity > 0

    def reduce_stock(self, quantity):
        """
        Reduce product stock by specified quantity

        Args:
            quantity: Quantity to reduce

        Raises:
            ValueError: If insufficient stock
        """
        if not self.can_sell(quantity):
            raise ValueError(f"Insufficient stock. Available: {self.stock}")
        self.stock -= quantity

    def add_stock(self, quantity):
        """
        Add stock to product

        Args:
            quantity: Quantity to add (must be > 0)
        """
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.stock += quantity

    def apply_discount(self, percentage):
        """
        Apply discount to product price

        Args:
            percentage: Discount percentage (0-100)
        """
        if percentage < 0 or percentage > 100:
            raise ValueError("Discount must be between 0 and 100%")
        self.price *= (1 - percentage / 100)

    def is_expired(self, current_date):
        """
        Check if product is expired

        Args:
            current_date: Date to check against

        Returns:
            Boolean indicating if product is expired
        """
        if not self.expiry_date:
            return False
        return self.expiry_date < current_date

    def get_total_value(self):
        """
        Calculate total inventory value

        Returns:
            Total value (price * stock)
        """
        return self.price * self.stock

    def to_dict(self):
        """Convert to dictionary for serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'stock': self.stock,
            'category': self.category,
            'expiry_date': self.expiry_date
        }

    @classmethod
    def from_dict(cls, data):
        """Create Product from dictionary"""
        return cls(
            product_id=data.get('id'),
            name=data.get('name'),
            price=data.get('price', 0),
            stock=data.get('stock', 0),
            category=data.get('category'),
            expiry_date=data.get('expiry_date')
        )
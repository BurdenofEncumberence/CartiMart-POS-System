"""
Sale Domain Model - Contains business logic for sales transactions
"""

from datetime import datetime
from typing import List, Dict
from Model.product import Product


class SaleItem:
    """Represents an item in a sale with business logic"""

    def __init__(self, product: Product, quantity: int):
        """Initialize sale item with product and quantity"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        self.product = product
        self.quantity = quantity
        self.unit_price = product.price
        self.subtotal = product.price * quantity

    def get_item_total(self):
        """Calculate item total price"""
        return self.unit_price * self.quantity


class Sale:
    """Domain model for sales transactions"""

    def __init__(self, transaction_id: str, cashier_id: int = None):
        """Initialize a sale transaction"""
        self.transaction_id = transaction_id
        self.cashier_id = cashier_id
        self.sale_time = datetime.now()
        self.items: List[SaleItem] = []
        self.subtotal = 0.0
        self.tax_rate = 0.12  # 12% sales tax
        self.tax_amount = 0.0
        self.total = 0.0
        self.cash_received = 0.0
        self.change = 0.0

    def add_item(self, product: Product, quantity: int):
        """Add item to sale with stock validation"""
        # Check if product can be sold
        if not product.can_sell(quantity):
            raise ValueError(
                f"Cannot sell {quantity} of {product.name}. "
                f"Only {product.stock} available."
            )

        # Update existing item if already in sale
        for item in self.items:
            if item.product.id == product.id:
                new_quantity = item.quantity + quantity
                if not product.can_sell(new_quantity):
                    raise ValueError(
                        f"Cannot add {quantity} more of {product.name}. "
                        f"Would exceed available stock of {product.stock}."
                    )
                item.quantity = new_quantity
                item.subtotal = item.unit_price * new_quantity
                self._calculate_totals()
                return

        # Add new item
        sale_item = SaleItem(product, quantity)
        self.items.append(sale_item)
        self._calculate_totals()

    def remove_item(self, product_id: int):
        """Remove item from sale by product ID"""
        self.items = [item for item in self.items if item.product.id != product_id]
        self._calculate_totals()

    def update_quantity(self, product_id: int, new_quantity: int):
        """Update item quantity with validation"""
        for item in self.items:
            if item.product.id == product_id:
                if new_quantity <= 0:
                    self.remove_item(product_id)
                    return

                if not item.product.can_sell(new_quantity):
                    raise ValueError(
                        f"Cannot update to {new_quantity} of {item.product.name}. "
                        f"Only {item.product.stock} available."
                    )

                item.quantity = new_quantity
                item.subtotal = item.unit_price * new_quantity
                self._calculate_totals()
                return

        raise ValueError(f"Product with ID {product_id} not found in sale")

    def _calculate_totals(self):
        """Calculate subtotal, tax, and total"""
        self.subtotal = sum(item.subtotal for item in self.items)
        self.tax_amount = self.subtotal * self.tax_rate
        self.total = self.subtotal + self.tax_amount

    def process_payment(self, cash_received: float):
        """Process payment and calculate change"""
        if not self.items:
            raise ValueError("Cannot process payment for empty sale")

        if cash_received < self.total:
            raise ValueError(
                f"Insufficient cash. Total: ${self.total:.2f}, "
                f"Received: ${cash_received:.2f}"
            )

        self.cash_received = cash_received
        self.change = cash_received - self.total
        return self.change

    def finalize_sale(self):
        """Finalize sale by reducing stock"""
        if self.cash_received < self.total:
            raise ValueError("Payment must be processed before finalizing sale")

        # Reduce stock for all items
        for item in self.items:
            item.product.reduce_stock(item.quantity)

        return self.get_summary()

    def get_summary(self) -> Dict:
        """Get sale summary for reporting"""
        return {
            'transaction_id': self.transaction_id,
            'cashier_id': self.cashier_id,
            'sale_time': self.sale_time,
            'items': [
                {
                    'product_id': item.product.id,
                    'product_name': item.product.name,
                    'quantity': item.quantity,
                    'unit_price': item.unit_price,
                    'subtotal': item.subtotal
                }
                for item in self.items
            ],
            'subtotal': self.subtotal,
            'tax_amount': self.tax_amount,
            'total': self.total,
            'cash_received': self.cash_received,
            'change': self.change
        }

    def is_empty(self):
        """Check if sale has no items"""
        return len(self.items) == 0

    def get_item_count(self):
        """Get total number of items in sale"""
        return sum(item.quantity for item in self.items)
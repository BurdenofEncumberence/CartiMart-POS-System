"""
Sale Service - Orchestrates sale business operations
"""

import datetime
import random
from Model.sale import Sale
from Model.product import Product
from repositories.database_repository import DatabaseRepository


class SaleService:
    """Service for sale-related business operations"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def create_sale(self, cashier_id=None):
        """Create new sale transaction"""
        transaction_id = self._generate_transaction_id()
        return Sale(transaction_id=transaction_id, cashier_id=cashier_id)

    def _generate_transaction_id(self):
        """Generate unique transaction ID"""
        date_str = datetime.datetime.now().strftime('%Y%m%d')
        random_num = random.randint(1000, 9999)
        return f"TXN-{date_str}-{random_num}"

    def process_sale(self, sale: Sale) -> int:
        """Process and save sale to database"""
        try:
            # Validate sale
            if sale.is_empty():
                raise ValueError("Cannot process empty sale")

            if sale.cash_received < sale.total:
                raise ValueError("Payment not processed")

            # Get sale summary
            sale_summary = sale.get_summary()

            # Prepare data for repository
            cart_items = []
            for item in sale_summary['items']:
                cart_items.append({
                    "product_id": item['product_id'],
                    "name": item['product_name'],
                    "qty": item['quantity'],
                    "price": item['unit_price'],
                    "subtotal": item['subtotal']
                })

            # Save to repository
            sale_id = self.repository.save_sale(
                transaction_id=sale.transaction_id,
                cart_items=cart_items,
                total_amount=sale.total,
                cash_received=sale.cash_received,
                change_amount=sale.change,
                user_id=sale.cashier_id
            )

            return sale_id

        except Exception as e:
            print(f"Error processing sale: {e}")
            return None
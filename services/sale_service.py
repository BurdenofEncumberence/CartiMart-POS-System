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
        """Generate unique transaction ID (business rule)"""
        date_str = datetime.datetime.now().strftime('%Y%m%d')
        random_num = random.randint(1000, 9999)
        return f"TXN-{date_str}-{random_num}"

    def process_sale(self, sale: Sale) -> int:
        """Process and save sale - SINGLE FIXED VERSION"""
        try:
            print("=== SALE SERVICE DEBUG ===")
            print(f"Sale object type: {type(sale)}")
            print(f"Sale cash_received: {sale.cash_received}")
            print(f"Sale total: {sale.total}")

            # Validate sale
            if sale.is_empty():
                print("Sale is empty!")
                raise ValueError("Cannot process empty sale")

            if sale.cash_received < sale.total:
                print(f"Payment error: cash_received={sale.cash_received}, total={sale.total}")
                raise ValueError("Payment not processed")

            # Get sale summary
            sale_summary = sale.get_summary()
            print(f"Sale summary items: {len(sale_summary['items'])}")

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

            print(f"Cart items prepared: {len(cart_items)} items")

            # Save to repository - IMPORTANT: Use save_sale not record_sale
            sale_id = self.repository.save_sale(
                transaction_id=sale.transaction_id,
                cart_items=cart_items,
                total_amount=sale.total,
                cash_received=sale.cash_received,
                change_amount=sale.change,
                user_id=sale.cashier_id
            )

            print(f"Repository returned sale_id: {sale_id}")

            if sale_id:
                print(f"✓ Sale {sale.transaction_id} saved with ID: {sale_id}")
            else:
                print(f"✗ Sale {sale.transaction_id} failed to save!")

            return sale_id

        except Exception as e:
            print(f"ERROR in process_sale: {e}")
            import traceback
            traceback.print_exc()
            return None
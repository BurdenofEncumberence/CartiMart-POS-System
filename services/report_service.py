"""
Report Service - Handles reporting and analytics operations
"""

from datetime import datetime, timedelta
from typing import List, Dict
from Model.product import Product
from Model.sale import Sale
from repositories.database_repository import DatabaseRepository


class ReportData:
    """Holds report data for sales transactions"""

    def __init__(self, transaction_id, total_amount, sale_time, items_summary):
        self.transaction_id = transaction_id
        self.total_amount = total_amount
        self.sale_time = sale_time
        self.time = sale_time  # For backward compatibility
        self.items_summary = items_summary


class StockAlert:
    """Holds stock alert information"""

    def __init__(self, product_id, name, category, price, stock, expiry_date):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock
        self.expiry_date = expiry_date


class CategoryValue:
    """Holds category value information"""

    def __init__(self, name, value):
        self.name = name
        self.value = value


class ReportService:
    """Service for generating reports and analytics"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def get_daily_sales(self, date) -> List[ReportData]:
        """Get daily sales report for a specific date"""
        try:
            raw_sales = self.repository.get_sales_by_date_range(date, date)
            sales_data = []

            for sale in raw_sales:
                if len(sale) >= 8:
                    sale_id, transaction_id, total_amount, sale_time, cash_received, change_amount, username, items_summary = sale
                    sales_data.append(ReportData(
                        transaction_id=transaction_id,
                        total_amount=float(total_amount),
                        sale_time=sale_time,
                        items_summary=items_summary
                    ))

            return sales_data
        except Exception as e:
            print(f"Error getting daily sales: {e}")
            return []

    def get_weekly_sales(self):
        """Get weekly sales report (last 7 days)"""
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=7)

            raw_sales = self.repository.get_sales_by_date_range(start_date, end_date)
            sales_data = []

            for sale in raw_sales:
                if len(sale) >= 8:
                    sale_id, transaction_id, total_amount, sale_time, cash_received, change_amount, username, items_summary = sale
                    sales_data.append(ReportData(
                        transaction_id=transaction_id,
                        total_amount=float(total_amount),
                        sale_time=sale_time,
                        items_summary=items_summary
                    ))

            return sales_data
        except Exception as e:
            print(f"Error getting weekly sales: {e}")
            return []

    def get_monthly_sales(self, start_date, end_date) -> List[ReportData]:
        """Get monthly sales report for date range"""
        try:
            raw_sales = self.repository.get_sales_by_date_range(start_date, end_date)
            sales_data = []

            for sale in raw_sales:
                if len(sale) >= 8:
                    sale_id, transaction_id, total_amount, sale_time, cash_received, change_amount, username, items_summary = sale
                    sales_data.append(ReportData(
                        transaction_id=transaction_id,
                        total_amount=float(total_amount),
                        sale_time=sale_time,
                        items_summary=items_summary
                    ))

            return sales_data
        except Exception as e:
            print(f"Error getting monthly sales: {e}")
            return []

    def get_stock_alerts(self, max_stock=5) -> List[StockAlert]:
        """Get low stock alerts for products with stock <= max_stock"""
        try:
            raw_alerts = self.repository.get_raw_products_by_stock_level(max_stock=max_stock)
            alerts = []

            for alert in raw_alerts:
                if len(alert) >= 6:
                    product_id, name, category, price, stock, expiry_date = alert
                    alerts.append(StockAlert(
                        product_id=product_id,
                        name=name,
                        category=category,
                        price=float(price),
                        stock=stock,
                        expiry_date=expiry_date
                    ))

            return alerts
        except Exception as e:
            print(f"Error getting stock alerts: {e}")
            return []

    def get_inventory_value(self) -> List[CategoryValue]:
        """Get inventory value grouped by category"""
        try:
            raw_values = self.repository.get_raw_inventory_value()
            category_values = []

            for value in raw_values:
                if len(value) >= 4:
                    category, item_count, total_stock, category_value = value
                    category_values.append(CategoryValue(
                        name=category if category else "Uncategorized",
                        value=float(category_value)
                    ))

            return category_values
        except Exception as e:
            print(f"Error getting inventory value: {e}")
            return []

    def get_recent_transactions(self, limit=10) -> List[ReportData]:
        """Get most recent transactions for today"""
        try:
            today = datetime.now().date()
            raw_sales = self.repository.get_sales_by_date_range(today, today)

            # Sort by time (most recent first) and limit
            sorted_sales = sorted(raw_sales, key=lambda x: x[3] if x[3] else datetime.min, reverse=True)
            limited_sales = sorted_sales[:limit]

            transactions = []
            for sale in limited_sales:
                if len(sale) >= 8:
                    sale_id, transaction_id, total_amount, sale_time, cash_received, change_amount, username, items_summary = sale
                    transactions.append(ReportData(
                        transaction_id=transaction_id,
                        total_amount=float(total_amount),
                        sale_time=sale_time,
                        items_summary=items_summary
                    ))

            return transactions
        except Exception as e:
            print(f"Error getting recent transactions: {e}")
            return []

    def get_top_products(self, limit=5, start_date=None, end_date=None) -> List[Dict]:
        """Get top selling products by quantity sold"""
        try:
            raw_products = self.repository.get_raw_top_selling_products(
                limit=limit,
                start_date=start_date,
                end_date=end_date
            )

            top_products = []
            for product in raw_products:
                if len(product) >= 3:
                    name, qty, revenue = product
                    top_products.append({
                        'name': name,
                        'quantity_sold': int(qty),
                        'revenue': float(revenue)
                    })

            return top_products
        except Exception as e:
            print(f"Error getting top products: {e}")
            return []

    def get_category_sales(self, start_date=None, end_date=None) -> Dict[str, Dict]:
        """Get sales data grouped by category"""
        try:
            raw_category_sales = self.repository.get_raw_sales_by_category(start_date, end_date)
            category_sales = {}

            for cat_sale in raw_category_sales:
                if len(cat_sale) >= 3:
                    category, items_sold, revenue = cat_sale[0], cat_sale[2], cat_sale[3]
                    category_name = category if category else "Uncategorized"
                    category_sales[category_name] = {
                        'items_sold': int(items_sold) if items_sold else 0,
                        'revenue': float(revenue) if revenue else 0.0
                    }

            return category_sales
        except Exception as e:
            print(f"Error getting category sales: {e}")
            return {}

    def generate_sales_analytics(self, start_date, end_date):
        """Generate comprehensive sales analytics for date range"""
        try:
            sales_data = self.get_monthly_sales(start_date, end_date)
            top_products = self.get_top_products(limit=5, start_date=start_date, end_date=end_date)
            category_sales = self.get_category_sales(start_date, end_date)

            # Calculate metrics
            total_sales = sum(sale.total_amount for sale in sales_data)
            transaction_count = len(sales_data)
            avg_transaction = total_sales / transaction_count if transaction_count > 0 else 0

            # Find top category
            top_category = "N/A"
            if category_sales:
                top_category = max(category_sales.items(), key=lambda x: x[1]['revenue'])[0]

            return {
                'total_sales': total_sales,
                'transaction_count': transaction_count,
                'avg_transaction': avg_transaction,
                'top_products': top_products,
                'category_sales': category_sales,
                'top_category': top_category
            }
        except Exception as e:
            print(f"Error generating sales analytics: {e}")
            return {}
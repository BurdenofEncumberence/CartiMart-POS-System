import warnings
warnings.filterwarnings("ignore", category=UserWarning)
from datetime import datetime, timedelta, date

from fpdf import FPDF
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('Agg')  # For headless operation
import io
import os
import tempfile


class PDFReportGenerator(FPDF):
    """Enhanced PDF report generator"""


    def __init__(self):
        super().__init__()
        self.WIDTH = 210
        self.HEIGHT = 297
        self.set_auto_page_break(auto=True, margin=12)
        self.alias_nb_pages()

    def header(self):
        """Page header with better visibility"""
        self.set_font('Arial', 'B', 16)
        self.set_text_color(0, 0, 0)  # Black text
        self.cell(0, 10, 'CartiMart POS System', 0, 1, 'C')

        self.set_font('Arial', 'I', 11)
        self.set_text_color(64, 64, 64)  # Dark gray
        self.cell(0, 6, 'Sales & Inventory Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        """Page footer"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 9)
        self.set_text_color(64, 64, 64)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', 0, 0, 'C')

    def chapter_title(self, title):
        """Section title with better visibility"""
        self.set_font('Arial', 'B', 13)
        self.set_fill_color(240, 245, 255)  # Very light blue
        self.set_text_color(0, 0, 0)  # Black text
        self.cell(0, 10, title, 0, 1, 'L', True)
        self.ln(4)

    def chapter_subtitle(self, subtitle):
        """Subsection title"""
        self.set_font('Arial', 'B', 11)
        self.set_text_color(0, 0, 0)  # Black text
        self.cell(0, 8, subtitle, 0, 1, 'L')
        self.ln(2)

    def create_data_table(self, headers, data, col_widths):
        """Create data table with FIXED colors for better visibility"""
        # Header row - FIXED: Use lighter blue with black text
        self.set_font('Arial', 'B', 10)
        self.set_fill_color(220, 235, 255)  # Light blue instead of dark blue
        self.set_text_color(0, 0, 0)  # Black text

        for i, header in enumerate(headers):
            self.cell(col_widths[i], 9, header, 1, 0, 'C', True)
        self.ln()

        # Data rows - FIXED: Better alternating colors
        self.set_font('Arial', '', 10)
        self.set_text_color(0, 0, 0)

        for row_idx, row in enumerate(data):
            # Alternate row colors for better readability
            if row_idx % 2 == 0:
                self.set_fill_color(255, 255, 255)  # White
            else:
                self.set_fill_color(245, 247, 250)  # Very light gray

            for i, cell in enumerate(row):
                self.cell(col_widths[i], 7, str(cell), 1, 0, 'L', fill=True)
            self.ln()

    def add_stat_box_row(self, stats):
        """Create statistics boxes with FIXED text visibility"""
        start_x = 10
        start_y = self.get_y()
        box_width = 60
        box_height = 22
        box_spacing = 5

        for i, (title, value, subtitle, color) in enumerate(stats):
            x_pos = start_x + i * (box_width + box_spacing)

            # Draw colored background
            self.set_fill_color(*color)
            self.rect(x_pos, start_y, box_width, box_height, 'F')

            # FIXED: Always use dark text for better visibility
            # Instead of calculating brightness, just use black text on all boxes
            text_color = (0, 0, 0)  # Always black

            # Title
            self.set_xy(x_pos, start_y + 2)
            self.set_text_color(*text_color)
            self.set_font('Arial', 'B', 9)
            self.cell(box_width, 5, title, 0, 1, 'C')

            # Main Value
            self.set_xy(x_pos, start_y + 8)
            self.set_font('Arial', 'B', 13)
            self.cell(box_width, 7, str(value), 0, 1, 'C')

            # Subtitle
            if subtitle:
                self.set_xy(x_pos, start_y + 17)
                self.set_font('Arial', 'I', 7)
                # Use slightly lighter but still readable color for subtitle
                self.set_text_color(64, 64, 64)
                self.cell(box_width, 3, subtitle, 0, 1, 'C')

        self.set_xy(start_x, start_y + box_height + 8)
        self.set_text_color(0, 0, 0)  # Reset to black

    def add_chart(self, title, data_dict, chart_type='bar'):
        """Create chart with FIXED colors for better visibility"""
        try:
            if not data_dict or len(data_dict) == 0:
                self.set_font('Arial', 'I', 10)
                self.cell(0, 8, "No data available for chart", 0, 1)
                return

            fig, ax = plt.subplots(figsize=(7.5, 4.5))
            # Set white background
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')

            keys = list(data_dict.keys())
            values = list(data_dict.values())

            if chart_type == 'bar':
                # FIXED: Use more visible, distinct colors
                colors = ['#2563EB', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6',
                          '#EC4899', '#14B8A6', '#F97316', '#6366F1', '#84CC16']
                bars = ax.bar(keys, values, color=colors[:len(keys)],
                              edgecolor='black', linewidth=1.5)

                ax.set_ylabel('Amount (PHP)', fontweight='bold', fontsize=11, color='black')
                ax.set_xlabel('Items', fontweight='bold', fontsize=11, color='black')

                # Add value labels on bars - FIXED: Black text
                if values and max(values) > 0:
                    max_value = max(values)
                    for bar in bars:
                        height = bar.get_height()
                        if height > 0:
                            ax.text(bar.get_x() + bar.get_width() / 2.,
                                    height + (max_value * 0.01),
                                    f'PHP {height:,.0f}',
                                    ha='center', va='bottom',
                                    fontsize=9, color='black', fontweight='bold')

                # Rotate labels if needed
                if keys and max(len(str(k)) for k in keys) > 10:
                    plt.xticks(rotation=45, ha='right', fontsize=9, color='black')
                else:
                    plt.xticks(fontsize=9, color='black')

                plt.yticks(fontsize=9, color='black')

            elif chart_type == 'pie':
                non_zero_data = {k: v for k, v in data_dict.items() if v > 0}
                if non_zero_data:
                    keys = list(non_zero_data.keys())
                    values = list(non_zero_data.values())

                    # FIXED: Use more distinct, visible colors
                    colors = ['#2563EB', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6',
                              '#EC4899', '#14B8A6', '#F97316', '#6366F1', '#84CC16']

                    wedges, texts, autotexts = ax.pie(
                        values, labels=keys, autopct='%1.1f%%',
                        startangle=90, colors=colors[:len(keys)],
                        textprops={'fontsize': 10, 'color': 'black', 'weight': 'bold'},
                        wedgeprops={'edgecolor': 'white', 'linewidth': 2}
                    )

                    # FIXED: Ensure percentage text is black and bold
                    for autotext in autotexts:
                        autotext.set_color('black')
                        autotext.set_fontweight('bold')
                        autotext.set_fontsize(10)

                    # FIXED: Ensure labels are black
                    for text in texts:
                        text.set_color('black')
                        text.set_fontweight('bold')

            # Title - FIXED: Black text
            ax.set_title(title, fontsize=13, pad=12, color='black', fontweight='bold')

            # Grid - FIXED: Light gray, more visible
            ax.grid(True, alpha=0.3, linestyle='-', color='gray')

            # Spines - FIXED: Darker border
            for spine in ax.spines.values():
                spine.set_edgecolor('#666666')
                spine.set_linewidth(1.5)

            plt.tight_layout()

            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                temp_file = tmp.name
                plt.savefig(temp_file, format='PNG', dpi=150,  # Higher DPI for clarity
                            bbox_inches='tight',
                            facecolor='white', edgecolor='none')
                plt.close(fig)

            self.ln(3)
            if os.path.exists(temp_file):
                img_width = self.WIDTH - 25
                self.image(temp_file, x=(self.WIDTH - img_width) / 2, w=img_width)
                os.remove(temp_file)

        except Exception as e:
            print(f"Error creating chart: {e}")
            import traceback
            traceback.print_exc()

    def add_recommendations(self, recommendations):
        """Add recommendations section"""
        self.chapter_title("Recommendations & Action Items")
        self.set_font('Arial', '', 10)
        self.set_text_color(0, 0, 0)

        for i, rec in enumerate(recommendations, 1):
            self.set_x(15)
            self.multi_cell(0, 7, f"{i}. {rec}")
            self.ln(2)

    def add_disclaimer(self):
        """Add report disclaimer"""
        self.ln(8)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(64, 64, 64)
        disclaimer = (
            "This report is generated automatically by CartiMart POS System. "
            "Report generated on: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        self.multi_cell(0, 5, disclaimer)

class ReportGenerator:
    @staticmethod
    def generate_daily_report(database_repository, date_str):
        """Generate COMPLETE daily report - FIXED date handling"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        # Convert date string to datetime object
        try:
            # Handle different date string formats
            if isinstance(date_str, str):
                if 'T' in date_str:  # ISO format with time
                    date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00')).date()
                else:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            elif isinstance(date_str, datetime):
                date_obj = date_str.date()
            elif isinstance(date_str, date):  # Assuming 'date' type is imported
                date_obj = date_str
            else:
                # Default to today if parsing fails
                date_obj = datetime.now().date()
        except Exception as e:
            print(f"Error parsing date {date_str}: {e}")
            date_obj = datetime.now().date()

        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 12, "DAILY SALES REPORT", 0, 1, 'C')

        pdf.set_font('Arial', 'I', 12)
        pdf.set_text_color(13, 110, 253)
        pdf.cell(0, 8, date_obj.strftime("%B %d, %Y"), 0, 1, 'C')
        pdf.ln(8)

        # Get all data - pass date object instead of string
        sales_data = database_repository.get_sales_by_date_range(date_obj, date_obj)
        top_products = database_repository.get_raw_top_selling_products(10, date_obj, date_obj)
        category_sales = database_repository.get_raw_sales_by_category(date_obj, date_obj)

        # Calculate statistics
        total_sales = sum(float(sale[2]) for sale in sales_data) if sales_data else 0.0
        total_transactions = len(sales_data) if sales_data else 0
        avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0

        # Executive Summary
        pdf.chapter_title("Executive Summary")
        stats = [
            ("Total Sales", f"PHP {total_sales:,.2f}", "Today's Revenue", (13, 110, 253)),
            ("Transactions", str(total_transactions), "Total Orders", (76, 175, 80)),
            ("Avg. Basket", f"PHP {avg_transaction:,.2f}", "Per Transaction", (255, 193, 7))
        ]
        pdf.add_stat_box_row(stats)
        pdf.ln(12)

        # Transaction Details
        if sales_data:
            pdf.chapter_subtitle("Transaction Details")
            headers = ["Time", "TXN ID", "Amount", "Items"]
            col_widths = [30, 45, 30, 85]

            table_data = []
            for sale in sales_data[:20]:
                if isinstance(sale[3], str):
                    time_str = sale[3][11:19] if len(sale[3]) > 10 else "N/A"
                elif hasattr(sale[3], 'strftime'):
                    time_str = sale[3].strftime("%H:%M:%S")
                else:
                    time_str = str(sale[3])[11:19] if sale[3] else "N/A"

                items_summary = sale[7] if len(sale) > 7 else "No details"
                if len(items_summary) > 40:
                    items_summary = items_summary[:40] + "..."

                table_data.append([
                    time_str,
                    sale[1],
                    f"PHP {float(sale[2]):,.2f}",
                    items_summary
                ])

            pdf.create_data_table(headers, table_data, col_widths)

        # Top Products
        if top_products:
            pdf.add_page()
            pdf.chapter_title("Top Selling Products")

            product_data = {}
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:20] + "..." if len(product[0]) > 20 else product[0]
                    revenue = float(product[2])
                    product_data[name] = revenue

            if product_data:
                pdf.add_chart("Top Products by Revenue", product_data, 'bar')

            # Product table
            pdf.ln(8)
            pdf.chapter_subtitle("Detailed Product Performance")
            headers = ["Product", "Qty Sold", "Revenue"]
            col_widths = [90, 45, 55]

            table_data = []
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:40] + "..." if len(product[0]) > 40 else product[0]
                    table_data.append([
                        name,
                        str(product[1]),
                        f"PHP {float(product[2]):,.2f}"
                    ])

            pdf.create_data_table(headers, table_data, col_widths)

        # Category Performance
        if category_sales:
            pdf.add_page()
            pdf.chapter_title("Category Performance")

            category_data = {}
            for category in category_sales:
                if len(category) >= 4:
                    cat_name = category[0] or "Uncategorized"
                    revenue = float(category[3])
                    category_data[cat_name] = revenue

            if category_data:
                pdf.add_chart("Revenue by Category", category_data, 'pie')

                pdf.ln(8)
                pdf.chapter_subtitle("Detailed Category Breakdown")
                headers = ["Category", "Items Sold", "Revenue"]
                col_widths = [70, 55, 65]

                table_data = []
                for cat in category_sales:
                    if len(cat) >= 4:
                        table_data.append([
                            cat[0] or "Uncategorized",
                            str(cat[2]),
                            f"PHP {float(cat[3]):,.2f}"
                        ])

                pdf.create_data_table(headers, table_data, col_widths)

        # Recommendations
        pdf.add_page()
        recommendations = [
            "Focus on promoting top-performing products.",
            "Monitor inventory levels for fast-moving items.",
            "Consider adjusting staffing during peak hours.",
            "Review customer feedback from transactions.",
            "Plan marketing campaigns based on popular categories."
        ]
        pdf.add_recommendations(recommendations)

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_monthly_report(model, year_month_str):
        """Generate COMPLETE monthly report - FIXED date handling"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        # Parse year and month from string (format: "YYYY-MM" or "2024-01")
        try:
            if isinstance(year_month_str, str):
                year_str, month_str = year_month_str.split('-')
                year = int(year_str)
                month = int(month_str)
            else:
                # If it's already a tuple/list or other format
                year = int(year_month_str[0]) if hasattr(year_month_str, '__getitem__') else datetime.now().year
                month = int(year_month_str[1]) if hasattr(year_month_str, '__getitem__') and len(
                    year_month_str) > 1 else datetime.now().month
        except Exception as e:
            print(f"Error parsing month selection {year_month_str}: {e}")
            year = datetime.now().year
            month = datetime.now().month

        # Calculate date range - FIXED: Proper end date calculation
        start_date = datetime(year, month, 1).date()

        if month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1).date() - timedelta(days=1)

        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 12, "MONTHLY SALES REPORT", 0, 1, 'C')

        pdf.set_font('Arial', 'I', 14)
        pdf.set_text_color(13, 110, 253)
        pdf.cell(0, 8, start_date.strftime("%B %Y"), 0, 1, 'C')
        pdf.ln(8)

        # Get all data
        sales_data = model.get_sales_by_date_range(start_date, end_date)
        top_products = model.get_raw_top_selling_products(10, start_date, end_date)
        category_sales = model.get_raw_sales_by_category(start_date, end_date)

        if not sales_data:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"No sales data found for {start_date.strftime('%B %Y')}", 0, 1, 'C')
            pdf.add_disclaimer()
            return pdf

        # Calculate statistics
        total_sales = sum(float(sale[2]) for sale in sales_data)
        total_transactions = len(sales_data)
        avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0

        # Executive Summary
        pdf.chapter_title(f"Monthly Summary: {start_date.strftime('%B %Y')}")
        stats = [
            ("Total Revenue", f"PHP {total_sales:,.0f}", "This Month", (13, 110, 253)),
            ("Transactions", str(total_transactions), "Completed", (76, 175, 80)),
            ("Avg. Sale", f"PHP {avg_transaction:,.0f}", "Per Transaction", (255, 193, 7))
        ]
        pdf.add_stat_box_row(stats)
        pdf.ln(12)

        # Daily trend
        pdf.chapter_subtitle("Daily Sales Trend")
        daily_sales = {}
        for sale in sales_data:
            sale_date = sale[3]
            if isinstance(sale_date, str):
                date_str = sale_date[:10]  # Get YYYY-MM-DD part
            elif hasattr(sale_date, 'strftime'):
                date_str = sale_date.strftime('%Y-%m-%d')
            else:
                continue

            if date_str not in daily_sales:
                daily_sales[date_str] = 0
            daily_sales[date_str] += float(sale[2])

        if len(daily_sales) > 0:
            # Sort by date and get all days in the month
            sorted_days = sorted(daily_sales.items())
            # Format dates for display
            chart_data = {}
            for day_str, amount in sorted_days:
                # Convert "2024-01-15" to "Jan 15"
                day_date = datetime.strptime(day_str, '%Y-%m-%d')
                display_date = day_date.strftime('%b %d')
                chart_data[display_date] = amount

            if chart_data:
                pdf.add_chart("Daily Revenue Trend", chart_data, 'bar')

        # Top Products
        if top_products:
            pdf.add_page()
            pdf.chapter_title("Top Selling Products")

            product_data = {}
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:20] + "..." if len(product[0]) > 20 else product[0]
                    revenue = float(product[2])
                    product_data[name] = revenue

            if product_data:
                pdf.add_chart("Top Products by Revenue", product_data, 'bar')

            pdf.ln(8)
            pdf.chapter_subtitle("Detailed Product Performance")
            headers = ["Product", "Qty Sold", "Revenue"]
            col_widths = [90, 45, 55]

            table_data = []
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:40] + "..." if len(product[0]) > 40 else product[0]
                    table_data.append([
                        name,
                        str(product[1]),
                        f"PHP {float(product[2]):,.2f}"
                    ])

            pdf.create_data_table(headers, table_data, col_widths)

        # Category Performance
        if category_sales:
            pdf.add_page()
            pdf.chapter_title("Category Performance")

            category_data = {}
            for category in category_sales:
                if len(category) >= 4:
                    cat_name = category[0] or "Uncategorized"
                    revenue = float(category[3])
                    category_data[cat_name] = revenue

            if category_data:
                pdf.add_chart("Revenue by Category", category_data, 'pie')

                pdf.ln(8)
                pdf.chapter_subtitle("Detailed Category Breakdown")
                headers = ["Category", "Items Sold", "Revenue"]
                col_widths = [70, 55, 65]

                table_data = []
                for cat in category_sales:
                    if len(cat) >= 4:
                        table_data.append([
                            cat[0] or "Uncategorized",
                            str(cat[2]),
                            f"PHP {float(cat[3]):,.2f}"
                        ])

                pdf.create_data_table(headers, table_data, col_widths)

        # Recommendations
        pdf.add_page()
        recommendations = [
            f"Total monthly revenue: PHP {total_sales:,.2f}",
            "Continue focusing on top-performing products.",
            "Plan inventory for next month based on this month's trends.",
            "Review slow-moving products and consider promotions.",
            "Analyze customer purchasing patterns for targeted marketing."
        ]
        pdf.add_recommendations(recommendations)

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_yearly_report(model, year):
        """Generate COMPLETE yearly report"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        pdf.set_font('Arial', 'B', 22)
        pdf.cell(0, 15, "YEARLY SALES REPORT", 0, 1, 'C')

        pdf.set_font('Arial', 'I', 16)
        pdf.set_text_color(13, 110, 253)
        pdf.cell(0, 10, str(year), 0, 1, 'C')
        pdf.ln(10)

        # Get data for entire year
        start_date = datetime(year, 1, 1).date()
        end_date = datetime(year, 12, 31).date()
        sales_data = model.get_sales_by_date_range(start_date, end_date)
        top_products = model.get_raw_top_selling_products(10, start_date, end_date)
        category_sales = model.get_raw_sales_by_category(start_date, end_date)

        if not sales_data:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"No sales data found for year {year}", 0, 1, 'C')
            pdf.add_disclaimer()
            return pdf

        # Calculate statistics
        total_sales = sum(float(sale[2]) for sale in sales_data)
        total_transactions = len(sales_data)
        avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0

        # Executive Summary
        pdf.chapter_title(f"Year {year} - Executive Summary")
        stats = [
            ("Annual Revenue", f"PHP {total_sales:,.0f}", "Total Sales", (13, 110, 253)),
            ("Transactions", f"{total_transactions:,}", "Year Total", (76, 175, 80)),
            ("Avg. Sale", f"PHP {avg_transaction:,.0f}", "Per Transaction", (255, 193, 7))
        ]
        pdf.add_stat_box_row(stats)
        pdf.ln(12)

        # Monthly breakdown
        pdf.chapter_subtitle("Monthly Performance")

        monthly_data = {}
        for sale in sales_data:
            sale_date = sale[3]
            if isinstance(sale_date, str):
                month_key = sale_date[:7]  # Get YYYY-MM part
            elif hasattr(sale_date, 'strftime'):
                month_key = sale_date.strftime('%Y-%m')
            else:
                continue

            if month_key not in monthly_data:
                monthly_data[month_key] = {'count': 0, 'total': 0}

            monthly_data[month_key]['count'] += 1
            monthly_data[month_key]['total'] += float(sale[2])

        # Monthly chart
        if monthly_data:
            chart_data = {}
            for month_key in sorted(monthly_data.keys()):
                month_name = datetime.strptime(month_key, '%Y-%m').strftime('%b')
                chart_data[month_name] = monthly_data[month_key]['total']

            if chart_data:
                pdf.add_chart("Monthly Revenue", chart_data, 'bar')

        # Monthly table
        pdf.ln(8)
        headers = ["Month", "Transactions", "Revenue"]
        col_widths = [60, 60, 70]

        table_data = []
        for month_key in sorted(monthly_data.keys()):
            month_name = datetime.strptime(month_key, '%Y-%m').strftime('%B %Y')
            table_data.append([
                month_name,
                str(monthly_data[month_key]['count']),
                f"PHP {monthly_data[month_key]['total']:,.2f}"
            ])

        pdf.create_data_table(headers, table_data, col_widths)

        # Top Products
        if top_products:
            pdf.add_page()
            pdf.chapter_title("Top Selling Products")

            product_data = {}
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:20] + "..." if len(product[0]) > 20 else product[0]
                    revenue = float(product[2])
                    product_data[name] = revenue

            if product_data:
                pdf.add_chart("Top Products by Revenue", product_data, 'bar')

            pdf.ln(8)
            pdf.chapter_subtitle("Detailed Product Performance")
            headers = ["Product", "Qty Sold", "Revenue"]
            col_widths = [90, 45, 55]

            table_data = []
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:40] + "..." if len(product[0]) > 40 else product[0]
                    table_data.append([
                        name,
                        str(product[1]),
                        f"PHP {float(product[2]):,.2f}"
                    ])

            pdf.create_data_table(headers, table_data, col_widths)

        # Category Performance
        if category_sales:
            pdf.add_page()
            pdf.chapter_title("Category Performance")

            category_data = {}
            for category in category_sales:
                if len(category) >= 4:
                    cat_name = category[0] or "Uncategorized"
                    revenue = float(category[3])
                    category_data[cat_name] = revenue

            if category_data:
                pdf.add_chart("Revenue by Category", category_data, 'pie')

                pdf.ln(8)
                pdf.chapter_subtitle("Detailed Category Breakdown")
                headers = ["Category", "Items Sold", "Revenue"]
                col_widths = [70, 55, 65]

                table_data = []
                for cat in category_sales:
                    if len(cat) >= 4:
                        table_data.append([
                            cat[0] or "Uncategorized",
                            str(cat[2]),
                            f"PHP {float(cat[3]):,.2f}"
                        ])

                pdf.create_data_table(headers, table_data, col_widths)

        # Recommendations
        pdf.add_page()
        recommendations = [
            f"Annual revenue achieved: PHP {total_sales:,.2f}",
            "Review yearly trends to set realistic goals for next year.",
            "Identify seasonal patterns and plan inventory accordingly.",
            "Recognize best-performing months and replicate strategies.",
            "Plan annual promotions based on category performance."
        ]
        pdf.add_recommendations(recommendations)

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_yearly_report_pdf_with_range(model, year, start_date, end_date):
        """
        Generate yearly report with custom date range

        Args:
            model: Database repository
            year: Year for the report
            start_date: Start date (date object)
            end_date: End date (date object)
        """
        pdf = PDFReportGenerator()
        pdf.add_page()

        # Format dates for display
        start_str = start_date.strftime("%B")
        end_str = end_date.strftime("%B")

        pdf.set_font('Arial', 'B', 22)
        pdf.cell(0, 15, f"SALES REPORT: {start_str} - {end_str} {year}", 0, 1, 'C')

        pdf.set_font('Arial', 'I', 16)
        pdf.set_text_color(13, 110, 253)
        pdf.cell(0, 10, f"{start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}", 0, 1, 'C')
        pdf.ln(10)

        # Get data for the date range
        sales_data = model.get_sales_by_date_range(start_date, end_date)
        top_products = model.get_raw_top_selling_products(10, start_date, end_date)
        category_sales = model.get_raw_sales_by_category(start_date, end_date)

        if not sales_data:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"No sales data found for this period", 0, 1, 'C')
            pdf.add_disclaimer()
            return pdf

        # Calculate statistics
        total_sales = sum(float(sale[2]) for sale in sales_data)
        total_transactions = len(sales_data)
        avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0

        # Executive Summary
        pdf.chapter_title(f"Period Summary: {start_str} - {end_str} {year}")
        stats = [
            ("Total Revenue", f"PHP {total_sales:,.0f}", "Period Total", (13, 110, 253)),
            ("Transactions", f"{total_transactions:,}", "Completed", (76, 175, 80)),
            ("Avg. Sale", f"PHP {avg_transaction:,.0f}", "Per Transaction", (255, 193, 7))
        ]
        pdf.add_stat_box_row(stats)
        pdf.ln(12)

        # Monthly breakdown if span is multiple months
        pdf.chapter_subtitle("Period Performance")

        monthly_data = {}
        for sale in sales_data:
            sale_date = sale[3]
            if isinstance(sale_date, str):
                month_key = sale_date[:7]  # Get YYYY-MM part
            elif hasattr(sale_date, 'strftime'):
                month_key = sale_date.strftime('%Y-%m')
            else:
                continue

            if month_key not in monthly_data:
                monthly_data[month_key] = {'count': 0, 'total': 0}

            monthly_data[month_key]['count'] += 1
            monthly_data[month_key]['total'] += float(sale[2])

        # Monthly chart if multiple months
        if len(monthly_data) > 1:
            chart_data = {}
            for month_key in sorted(monthly_data.keys()):
                month_name = datetime.strptime(month_key, '%Y-%m').strftime('%b')
                chart_data[month_name] = monthly_data[month_key]['total']

            if chart_data:
                pdf.add_chart("Revenue by Month", chart_data, 'bar')

        # Monthly table
        pdf.ln(8)
        headers = ["Month", "Transactions", "Revenue"]
        col_widths = [60, 60, 70]

        table_data = []
        for month_key in sorted(monthly_data.keys()):
            month_name = datetime.strptime(month_key, '%Y-%m').strftime('%B %Y')
            table_data.append([
                month_name,
                str(monthly_data[month_key]['count']),
                f"PHP {monthly_data[month_key]['total']:,.2f}"
            ])

        pdf.create_data_table(headers, table_data, col_widths)

        # Top Products
        if top_products:
            pdf.add_page()
            pdf.chapter_title("Top Selling Products")

            product_data = {}
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:20] + "..." if len(product[0]) > 20 else product[0]
                    revenue = float(product[2])
                    product_data[name] = revenue

            if product_data:
                pdf.add_chart("Top Products by Revenue", product_data, 'bar')

            pdf.ln(8)
            pdf.chapter_subtitle("Detailed Product Performance")
            headers = ["Product", "Qty Sold", "Revenue"]
            col_widths = [90, 45, 55]

            table_data = []
            for product in top_products:
                if len(product) >= 3:
                    name = product[0][:40] + "..." if len(product[0]) > 40 else product[0]
                    table_data.append([
                        name,
                        str(product[1]),
                        f"PHP {float(product[2]):,.2f}"
                    ])

            pdf.create_data_table(headers, table_data, col_widths)

        # Category Performance
        if category_sales:
            pdf.add_page()
            pdf.chapter_title("Category Performance")

            category_data = {}
            for category in category_sales:
                if len(category) >= 4:
                    cat_name = category[0] or "Uncategorized"
                    revenue = float(category[3])
                    category_data[cat_name] = revenue

            if category_data:
                pdf.add_chart("Revenue by Category", category_data, 'pie')

                pdf.ln(8)
                pdf.chapter_subtitle("Detailed Category Breakdown")
                headers = ["Category", "Items Sold", "Revenue"]
                col_widths = [70, 55, 65]

                table_data = []
                for cat in category_sales:
                    if len(cat) >= 4:
                        table_data.append([
                            cat[0] or "Uncategorized",
                            str(cat[2]),
                            f"PHP {float(cat[3]):,.2f}"
                        ])

                pdf.create_data_table(headers, table_data, col_widths)

        # Recommendations
        pdf.add_page()
        recommendations = [
            f"Period revenue achieved: PHP {total_sales:,.2f}",
            "Review period trends for future planning.",
            "Identify patterns in top-performing months.",
            "Plan inventory based on category performance.",
            "Use insights for next period's strategy."
        ]
        pdf.add_recommendations(recommendations)

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_inventory_report(model):
        """Generate inventory report"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 12, "INVENTORY REPORT", 0, 1, 'C')
        pdf.ln(8)

        # Get inventory data
        try:
            inventory_data = model.get_all_products()

            if inventory_data:
                pdf.chapter_title("Current Inventory Status")
                headers = ["ID", "Product Name", "Category", "Price", "Stock", "Status"]
                col_widths = [15, 60, 40, 30, 20, 25]

                table_data = []
                for item in inventory_data:
                    status = "In Stock" if item[4] > 5 else "Low Stock" if item[4] > 0 else "Out of Stock"
                    table_data.append([
                        str(item[0]),
                        item[1][:30] + "..." if len(item[1]) > 30 else item[1],
                        item[2],
                        f"PHP {float(item[3]):.2f}",
                        str(item[4]),
                        status
                    ])

                pdf.create_data_table(headers, table_data, col_widths)
            else:
                pdf.set_font('Arial', 'I', 12)
                pdf.cell(0, 10, "No inventory data available", 0, 1, 'C')

        except Exception as e:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"Error loading inventory: {str(e)}", 0, 1, 'C')

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_product_performance_report(model, days=30):
        """Generate product performance report"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 12, f"PRODUCT PERFORMANCE REPORT", 0, 1, 'C')
        pdf.set_font('Arial', 'I', 12)
        pdf.cell(0, 8, f"Last {days} Days", 0, 1, 'C')
        pdf.ln(8)

        try:
            top_products = model.get_raw_top_selling_products(20, start_date, end_date)

            if top_products:
                pdf.chapter_title("Top Performing Products")
                headers = ["Product", "Quantity Sold", "Revenue", "Avg Price"]
                col_widths = [70, 35, 45, 40]

                table_data = []
                for product in top_products:
                    if len(product) >= 3:
                        name = product[0][:40] + "..." if len(product[0]) > 40 else product[0]
                        qty = int(product[1])
                        revenue = float(product[2])
                        avg_price = revenue / qty if qty > 0 else 0

                        table_data.append([
                            name,
                            str(qty),
                            f"PHP {revenue:,.2f}",
                            f"PHP {avg_price:,.2f}"
                        ])

                pdf.create_data_table(headers, table_data, col_widths)
            else:
                pdf.set_font('Arial', 'I', 12)
                pdf.cell(0, 10, "No product performance data available", 0, 1, 'C')

        except Exception as e:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"Error loading product data: {str(e)}", 0, 1, 'C')

        pdf.add_disclaimer()
        return pdf

    @staticmethod
    def generate_user_activity_report(model, days=7):
        """Generate user activity report"""
        pdf = PDFReportGenerator()
        pdf.add_page()

        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 12, f"USER ACTIVITY REPORT", 0, 1, 'C')
        pdf.set_font('Arial', 'I', 12)
        pdf.cell(0, 8, f"Last {days} Days", 0, 1, 'C')
        pdf.ln(8)

        try:
            # Get recent sales to show user activity
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            sales_data = model.get_sales_by_date_range(start_date, end_date)

            if sales_data:
                pdf.chapter_title("Recent Transactions by User")

                # Group by user
                user_activity = {}
                for sale in sales_data:
                    if len(sale) >= 7:
                        username = sale[6] if sale[6] else "Guest"
                        if username not in user_activity:
                            user_activity[username] = {'count': 0, 'total': 0.0}
                        user_activity[username]['count'] += 1
                        user_activity[username]['total'] += float(sale[2])

                if user_activity:
                    headers = ["Username", "Transactions", "Total Sales", "Avg Sale"]
                    col_widths = [50, 35, 50, 35]

                    table_data = []
                    for username, data in sorted(user_activity.items(),
                                                 key=lambda x: x[1]['total'], reverse=True):
                        avg_sale = data['total'] / data['count'] if data['count'] > 0 else 0
                        table_data.append([
                            username,
                            str(data['count']),
                            f"PHP {data['total']:,.2f}",
                            f"PHP {avg_sale:,.2f}"
                        ])

                    pdf.create_data_table(headers, table_data, col_widths)
                else:
                    pdf.set_font('Arial', 'I', 12)
                    pdf.cell(0, 10, "No user activity data available", 0, 1, 'C')
            else:
                pdf.set_font('Arial', 'I', 12)
                pdf.cell(0, 10, "No sales data available", 0, 1, 'C')

        except Exception as e:
            pdf.set_font('Arial', 'I', 12)
            pdf.cell(0, 10, f"Error loading user activity: {str(e)}", 0, 1, 'C')

        pdf.add_disclaimer()
        return pdf

# Wrapper functions - UPDATED to handle string inputs
def generate_daily_report_pdf(model, date_str):
    """Generate daily report from date string (YYYY-MM-DD)"""
    return ReportGenerator.generate_daily_report(model, date_str)


def generate_monthly_report_pdf(model, year_month_str):
    """Generate monthly report from year-month string (YYYY-MM)"""
    return ReportGenerator.generate_monthly_report(model, year_month_str)


def generate_yearly_report_pdf(model, year):
    """Generate yearly report"""
    return ReportGenerator.generate_yearly_report(model, year)


def generate_inventory_report_pdf(model):
    """Wrapper for inventory report"""
    return ReportGenerator.generate_inventory_report(model)


def generate_product_performance_report_pdf(model, days=30):
    """Wrapper for product performance report"""
    return ReportGenerator.generate_product_performance_report(model, days)


def generate_user_activity_report_pdf(model, days=7):
    """Wrapper for user activity report"""
    return ReportGenerator.generate_user_activity_report(model, days)


# Export classes and functions
__all__ = ['PDFReportGenerator', 'ReportGenerator',
           'generate_daily_report_pdf', 'generate_monthly_report_pdf',
           'generate_yearly_report_pdf', 'generate_inventory_report_pdf',
           'generate_product_performance_report_pdf', 'generate_user_activity_report_pdf']
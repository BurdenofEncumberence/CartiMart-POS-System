# import_products.py
import random
from datetime import date
import sys
import os

# Add the Model directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import your model
from Model.model import TodoModel


def import_products():
    """Bulk import products into the database"""

    # Initialize database connection
    print("Connecting to database...")
    model = TodoModel()

    # Define your products as (category, name, price)
    products_to_add = [
        # Food Items
        ("Food", "Nissin Cup Noodles", 28.00),
        ("Food", "SkyFlakes Crackers", 8.00),
        ("Food", "Fita Biscuits", 9.00),
        ("Food", "Oishi Prawn Crackers", 12.00),
        ("Food", "Nova Country Cheddar", 18.00),
        ("Food", "V-Cut Spicy BBQ", 18.00),
        ("Food", "Clover Chips", 10.00),
        ("Food", "Chippy Red", 10.00),
        ("Food", "Boy Bawang Garlic", 5.00),
        ("Food", "Nagaraya Adobo", 15.00),
        ("Food", "Ding Dong Mix", 12.00),
        ("Food", "Magic Flakes", 7.00),
        ("Food", "Rebisco Crackers", 8.00),
        ("Food", "Hansel Mocha", 7.00),
        ("Food", "Fudgee Barr Choco", 8.00),
        ("Food", "Lemon Square Cheese", 8.00),
        ("Food", "Choc Nut Pack", 35.00),
        ("Food", "Flat Tops Box", 40.00),
        ("Food", "Curly Tops Box", 40.00),
        ("Food", "Cloud 9 Bar", 10.00),
        ("Food", "Maxx Candy Pack", 25.00),
        ("Food", "XO Coffee Candy", 25.00),
        ("Food", "Potchi Strawberry", 20.00),
        ("Food", "Century Tuna Flakes", 32.00),
        ("Food", "555 Sardines Red", 22.00),
        ("Food", "Ligo Sardines Green", 22.00),
        ("Food", "Argentina Corned Beef", 38.00),
        ("Food", "Purefoods Corned Beef", 65.00),
        ("Food", "CDO Meat Loaf", 25.00),
        ("Food", "Maling Luncheon Meat", 45.00),
        ("Food", "Spam Lite", 180.00),
        ("Food", "Monay Big", 5.00),
        ("Food", "Jasmine Rice 1kg", 52.00),
        ("Food", "Sinandomeng 1kg", 48.00),
        ("Food", "Silver Swan Soy Sauce", 15.00),
        ("Food", "Datu Puti Vinegar", 15.00),
        ("Food", "Jufran Banana Ketchup", 18.00),
        ("Food", "Mang Tomas Sarsa", 25.00),
        ("Food", "UFC Spaghetti Sauce", 30.00),
        ("Food", "White Sugar 1/4kg", 25.00),
        ("Food", "Iodized Salt Pack", 10.00),
        ("Food", "Magic Sarap Sachet", 4.00),
        ("Food", "Knorr Cubes Chicken", 6.00),
        ("Food", "Ajinomoto Pack", 5.00),
        ("Food", "Golden Fiesta Oil", 35.00),
        ("Food", "Star Margarine", 25.00),
        ("Food", "Eden Cheese Box", 55.00),

        # Beverages
        ("Beverages", "Coke Mismo", 15.00),
        ("Beverages", "Royal Tru Orange", 15.00),
        ("Beverages", "Sprite Can", 25.00),
        ("Beverages", "Mountain Dew", 16.00),
        ("Beverages", "7-Up Bot", 15.00),
        ("Beverages", "Pepsi Blue", 15.00),
        ("Beverages", "C2 Apple 500ml", 22.00),
        ("Beverages", "C2 Lemon 500ml", 22.00),
        ("Beverages", "Smart C Orange", 25.00),
        ("Beverages", "Gatorade Blue", 35.00),
        ("Beverages", "Sting Energy Drink", 18.00),
        ("Beverages", "Cobra Energy Drink", 18.00),
        ("Beverages", "Red Bull Can", 45.00),
        ("Beverages", "Summit Water 500ml", 15.00),
        ("Beverages", "Nescafe Original Stick", 5.00),
        ("Beverages", "Kopiko Blanca", 6.00),
        ("Beverages", "Kopiko Brown", 6.00),
        ("Beverages", "San Mig 3-in-1", 5.00),
        ("Beverages", "Milo Sachet", 8.00),
        ("Beverages", "Bear Brand Swak", 12.00),
        ("Beverages", "Alpine Milk", 45.00),
        ("Beverages", "Tang Orange Pack", 18.00),
        ("Beverages", "Tang Pineapple", 18.00),
        ("Beverages", "Nestea Lemon", 15.00),
        ("Beverages", "San Mig Light", 45.00),
        ("Beverages", "Red Horse Stallion", 40.00),
        ("Beverages", "Pale Pilsen", 42.00),
        ("Beverages", "Tanduay Rhum", 60.00),
        ("Beverages", "Emperador Light", 85.00),
        ("Beverages", "Ginebra San Miguel", 75.00),
        ("Beverages", "Alfonso Brandy", 150.00),
        ("Beverages", "Yakult", 12.00),
        ("Beverages", "Dutch Mill Strawberry", 25.00),
        ("Beverages", "Chuckie Choco", 28.00),

        # Essentials
        ("Essentials", "Safeguard White", 25.00),
        ("Essentials", "Palmolive Green", 6.00),
        ("Essentials", "Sunsilk Pink", 6.00),
        ("Essentials", "Cream Silk Blue", 7.00),
        ("Essentials", "Head & Shoulders", 7.00),
        ("Essentials", "Colgate Sachet", 10.00),
        ("Essentials", "Close-up Sachet", 10.00),
        ("Essentials", "Oral-B Toothbrush", 35.00),
        ("Essentials", "Listerine Small", 50.00),
        ("Essentials", "Green Cross Alcohol", 45.00),
        ("Essentials", "Casino Alcohol", 40.00),
        ("Essentials", "Cleene Cotton", 15.00),
        ("Essentials", "Sanicare Wipes", 35.00),
        ("Essentials", "Joy Dishwashing", 8.00),
        ("Essentials", "Axion Paste", 25.00),
        ("Essentials", "Scotch Brite Sponge", 15.00),
        ("Essentials", "Ariel Powder 70g", 12.00),
        ("Essentials", "Tide Bar", 15.00),
        ("Essentials", "Surf Powder Cherry", 8.00),
        ("Essentials", "Downy Sunrise", 6.00),
        ("Essentials", "Zonrox Bleach", 20.00),
        ("Essentials", "Tissue Roll Single", 10.00),
        ("Essentials", "Modess Pad", 8.00),
        ("Essentials", "Whisper Wings", 7.00),
        ("Essentials", "Face Mask", 5.00),
        ("Essentials", "Biogesic Tab", 5.00),
        ("Essentials", "Neozep Tab", 6.00),
        ("Essentials", "Bioflu Tab", 7.00),
        ("Essentials", "Alaxan FR", 8.00),
        ("Essentials", "Band-Aid Strip", 3.00),
        ("Essentials", "Eveready Battery AA", 20.00),
        ("Essentials", "Posporo (Matches)", 2.00),
        ("Essentials", "Mosquito Coil", 15.00),
    ]

    print("=" * 60)
    print("CARTIMART BULK PRODUCT IMPORTER")
    print("=" * 60)
    print(f"\nTotal products to process: {len(products_to_add)}")
    print("\nStarting bulk import...\n")

    # Statistics counters
    stats = {
        'added': 0,
        'existing': 0,
        'errors': [],
        'total_in_db': 0
    }

    for category, name, price in products_to_add:
        # 1. Check if product already exists to avoid duplicates
        existing_product = model.get_product_by_name(name)

        if existing_product:
            stats['existing'] += 1
            # Optional: Print skipped items
            # print(f"⚠ Skipped: {name} (Already exists)")
        else:
            # 2. Generate random stock
            stock = random.randint(5, 100)

            # 3. Set expiry date logic
            expiry = None
            if category == "Food":
                # Random expiry between 6 months to 2 years from now
                expiry = date(2025, random.randint(1, 12), random.randint(1, 28))

            # 4. Add to database using existing model method
            try:
                result = model.add_product(name, category, price, stock, expiry)

                if result:
                    stats['added'] += 1
                    print(f"✓ Added: {name} - ₱{price} ({stock} pcs)")
                else:
                    stats['errors'].append(f"Failed to add {name}")
            except Exception as e:
                stats['errors'].append(f"Error adding {name}: {str(e)}")

    # Get final count
    all_products = model.get_all_products()
    stats['total_in_db'] = len(all_products)

    # Display results
    print("\n" + "=" * 60)
    print("IMPORT COMPLETE!")
    print("=" * 60)
    print(f"✓ Successfully added: {stats['added']} products")
    print(f"⚠ Already existing: {stats['existing']} products")
    print(f"✗ Errors: {len(stats['errors'])} issues")
    print(f"📦 Total products in system: {stats['total_in_db']}")

    if stats['errors']:
        print("\nErrors encountered:")
        for error in stats['errors'][:10]:  # Show first 10 errors
            print(f"  - {error}")

    print("\n✅ Database updated! You can now run your main application.")
    model.close()


if __name__ == "__main__":
    import_products()
"""
Product catalog generator
Generates 100 realistic products across 5 categories
"""

from typing import List, Dict
from decimal import Decimal
import random


class ProductCatalog:
    """Generate and manage product catalog"""

    CATEGORIES = {
        "Electronics": [
            "Wireless Headphones", "Bluetooth Speaker", "Smartwatch", "Laptop Stand",
            "USB-C Hub", "Mechanical Keyboard", "Gaming Mouse", "Webcam HD",
            "Portable Charger", "Phone Case", "Screen Protector", "Wireless Earbuds",
            "Smart Light Bulb", "4K Monitor", "Tablet 10-inch", "External SSD",
            "HDMI Cable", "Laptop Sleeve", "Desk Lamp LED", "Cable Organizer"
        ],
        "Clothing": [
            "Cotton T-Shirt", "Denim Jeans", "Hoodie Pullover", "Running Shorts",
            "Yoga Pants", "Winter Jacket", "Summer Dress", "Polo Shirt",
            "Cargo Pants", "Sweater Crewneck", "Tank Top", "Track Pants",
            "Button-Down Shirt", "Cardigan", "Leggings", "Sweatpants",
            "Blazer", "Maxi Skirt", "Athletic Shorts", "Flannel Shirt"
        ],
        "Home & Kitchen": [
            "Coffee Maker", "Blender 800W", "Air Fryer", "Stainless Steel Pot Set",
            "Non-Stick Frying Pan", "Knife Set", "Cutting Board Bamboo", "Dish Rack",
            "Storage Containers", "Throw Pillows", "Area Rug 5x7", "Picture Frames",
            "Table Lamp", "Wall Clock", "Curtains Blackout", "Bath Towels",
            "Bed Sheets Queen", "Comforter Set", "Shower Curtain", "Laundry Basket"
        ],
        "Sports & Outdoors": [
            "Yoga Mat", "Dumbbells Set", "Resistance Bands", "Jump Rope",
            "Water Bottle Insulated", "Gym Bag", "Protein Shaker", "Foam Roller",
            "Camping Tent 4-Person", "Sleeping Bag", "Hiking Backpack", "Camping Chair",
            "Bicycle Helmet", "Bike Lock", "Running Belt", "Sports Gloves",
            "Tennis Racket", "Soccer Ball", "Basketball", "Frisbee"
        ],
        "Books & Media": [
            "Fiction Best Seller", "Self-Help Book", "Cookbook", "Travel Guide",
            "Biography", "Science Fiction Novel", "Mystery Thriller", "Fantasy Series",
            "Business Strategy Book", "Personal Finance Guide", "History Book",
            "Art & Design Book", "Programming Guide", "Children's Book", "Comic Book",
            "Poetry Collection", "Graphic Novel", "Audiobook Subscription", "E-Reader",
            "Book Light"
        ]
    }

    # Price ranges for each category (min, max)
    PRICE_RANGES = {
        "Electronics": (15.99, 299.99),
        "Clothing": (12.99, 89.99),
        "Home & Kitchen": (9.99, 149.99),
        "Sports & Outdoors": (8.99, 199.99),
        "Books & Media": (5.99, 39.99)
    }

    def __init__(self):
        """Initialize product catalog"""
        self.products = self._generate_products()

    def _generate_products(self) -> List[Dict]:
        """Generate 100 products across all categories"""
        products = []
        product_id = 1

        for category, items in self.CATEGORIES.items():
            min_price, max_price = self.PRICE_RANGES[category]

            for item_name in items:
                price = round(random.uniform(min_price, max_price), 2)
                products.append({
                    'product_id': product_id,
                    'product_name': item_name,
                    'product_category': category,
                    'base_price': Decimal(str(price))
                })
                product_id += 1

        return products

    def get_product(self, product_id: int) -> Dict:
        """Get product by ID"""
        if 1 <= product_id <= len(self.products):
            return self.products[product_id - 1]
        return self.get_random_product()

    def get_random_product(self) -> Dict:
        """Get a random product"""
        return random.choice(self.products)

    def get_products_by_category(self, category: str) -> List[Dict]:
        """Get all products in a category"""
        return [p for p in self.products if p['product_category'] == category]

    def get_random_products(self, count: int) -> List[Dict]:
        """Get multiple random products"""
        return random.sample(self.products, min(count, len(self.products)))

    def get_all_products(self) -> List[Dict]:
        """Get all products"""
        return self.products

    def get_category_for_product(self, product_id: int) -> str:
        """Get category for a product ID"""
        product = self.get_product(product_id)
        return product['product_category']

    def export_to_csv(self, filepath: str):
        """Export catalog to CSV for dbt seed"""
        import csv

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['product_id', 'product_name', 'product_category', 'base_price'])
            writer.writeheader()
            for product in self.products:
                writer.writerow({
                    'product_id': product['product_id'],
                    'product_name': product['product_name'],
                    'product_category': product['product_category'],
                    'base_price': float(product['base_price'])
                })


# Global product catalog instance
_catalog = None


def get_product_catalog() -> ProductCatalog:
    """Get or create the global product catalog instance"""
    global _catalog
    if _catalog is None:
        _catalog = ProductCatalog()
    return _catalog


if __name__ == "__main__":
    # Test the catalog
    catalog = ProductCatalog()
    print(f"Generated {len(catalog.get_all_products())} products")
    print(f"\nSample products:")
    for product in catalog.get_random_products(5):
        print(f"  {product['product_id']}: {product['product_name']} "
              f"({product['product_category']}) - ${product['base_price']}")

    # Export to CSV
    catalog.export_to_csv('product_catalog.csv')
    print(f"\nCatalog exported to product_catalog.csv")

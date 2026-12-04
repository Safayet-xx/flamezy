"""
Fills the database with a sample menu.

    python manage.py seed_menu              # adds the sample menu, resetting those items
    python manage.py seed_menu --if-empty   # only adds it when there is no menu yet

Safe to run more than once: items are matched by their menu number.
run.bat uses --if-empty, so prices you change in the admin are kept.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from menu.models import Category, MenuItem

MENU = {
    ("Doner", "doner", 1): [
        (1, "Classic doner", "Chicken or lamb carved off the spit into toasted Turkish bread, with salad, red cabbage, onion and our three sauces.", "8.50", {"is_featured": True}),
        (2, "Chilli doner", "Chicken doner with fresh green chillies, pickled peppers and hot chilli sauce.", "9.00", {"is_spicy": True, "is_featured": True}),
        (3, "Halloumi and veg doner", "Grilled halloumi, roast peppers and aubergine with salad and garlic sauce.", "8.50", {"is_vegetarian": True, "is_featured": True}),
        (4, "Doner durum", "The classic filling rolled in thin lavash bread and pressed on the grill.", "8.50", {"is_featured": True}),
    ],
    ("Boxes", "boxes", 2): [
        (5, "Doner box", "Doner meat over fries or rice, with salad and two sauces.", "9.50", {"is_featured": True}),
        (6, "Falafel box", "Six falafel over rice with hummus, salad and tahini.", "8.50", {"is_vegetarian": True}),
        (7, "Mixed grill box", "Doner, chicken shish and kofte over rice with grilled tomato and peppers.", "12.50", {}),
    ],
    ("Sides", "sides", 3): [
        (8, "Fries", "Skin-on fries with sea salt.", "3.00", {"is_vegetarian": True}),
        (9, "Cheesy chilli fries", "Fries under melted cheese, chilli sauce and jalapenos.", "4.50", {"is_vegetarian": True, "is_spicy": True}),
        (10, "Halloumi fries", "Five sticks of fried halloumi with sweet chilli dip.", "5.00", {"is_vegetarian": True}),
    ],
    ("Drinks", "drinks", 4): [
        (11, "Ayran", "Cold salted yoghurt drink.", "1.80", {"is_vegetarian": True}),
        (12, "Canned drink", "Cola, lemonade or orange.", "1.50", {"is_vegetarian": True}),
        (13, "Turkish tea", "Black tea served in a tulip glass.", "1.50", {"is_vegetarian": True}),
    ],
}


class Command(BaseCommand):
    help = "Load a sample takeaway menu"

    def add_arguments(self, parser):
        parser.add_argument("--if-empty", action="store_true", help="Skip if the menu already has items")

    def handle(self, *args, **options):
        if options["if_empty"] and MenuItem.objects.exists():
            self.stdout.write("Menu already has items, leaving it as it is")
            return

        count = 0
        for (cat_name, slug, position), items in MENU.items():
            category, _ = Category.objects.update_or_create(
                slug=slug, defaults={"name": cat_name, "position": position}
            )
            for number, name, description, price, flags in items:
                MenuItem.objects.update_or_create(
                    number=number,
                    defaults={
                        "category": category,
                        "name": name,
                        "description": description,
                        "price": Decimal(price),
                        **flags,
                    },
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"Menu ready: {count} items"))

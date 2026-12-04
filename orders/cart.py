"""
A simple shopping cart stored in the user's session.

The session holds two keys:
    "cart"       -> {"<menu item id>": quantity, ...}
    "order_type" -> "collection" or "delivery"

Prices are always read from the database, never from the session,
so a customer cannot change what they pay.
"""

from decimal import Decimal

from django.conf import settings

from menu.models import MenuItem

CART_KEY = "cart"
ORDER_TYPE_KEY = "order_type"
MAX_QUANTITY = 20


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(CART_KEY, {})

    # --- changing the cart -------------------------------------------------

    def add(self, item_id, quantity=1):
        key = str(item_id)
        new_quantity = self.items.get(key, 0) + quantity
        self.items[key] = min(new_quantity, MAX_QUANTITY)
        self.save()

    def set_quantity(self, item_id, quantity):
        key = str(item_id)
        if quantity > 0:
            self.items[key] = min(quantity, MAX_QUANTITY)
        else:
            self.items.pop(key, None)
        self.save()

    def clear(self):
        self.items = {}
        self.save()

    def save(self):
        self.session[CART_KEY] = self.items
        self.session.modified = True

    # --- collection or delivery -------------------------------------------

    @property
    def order_type(self):
        return self.session.get(ORDER_TYPE_KEY, "collection")

    def set_order_type(self, order_type):
        if order_type in ("collection", "delivery"):
            self.session[ORDER_TYPE_KEY] = order_type

    # --- reading the cart -------------------------------------------------

    def count(self):
        return sum(self.items.values())

    def summary(self):
        """Everything the cart and checkout pages need, worked out in one place."""
        menu_items = MenuItem.objects.filter(id__in=self.items.keys(), is_available=True)

        lines = []
        for item in menu_items:
            quantity = self.items[str(item.id)]
            lines.append({"item": item, "quantity": quantity, "total": item.price * quantity})

        # Drop anything that was removed from the menu since it was added
        if len(lines) != len(self.items):
            self.items = {str(line["item"].id): line["quantity"] for line in lines}
            self.save()

        subtotal = sum((line["total"] for line in lines), Decimal("0.00"))
        is_delivery = self.order_type == "delivery"
        delivery_fee = settings.DELIVERY_FEE if is_delivery and lines else Decimal("0.00")
        below_minimum = is_delivery and subtotal < settings.MIN_DELIVERY_ORDER

        return {
            "lines": lines,
            "subtotal": subtotal,
            "delivery_fee": delivery_fee,
            "total": subtotal + delivery_fee,
            "order_type": self.order_type,
            "below_minimum": below_minimum,
            "min_delivery_order": settings.MIN_DELIVERY_ORDER,
        }

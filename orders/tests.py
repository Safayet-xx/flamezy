from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from menu.models import Category, MenuItem

from .models import Order


class OrderFlowTests(TestCase):
    def setUp(self):
        doner = Category.objects.create(name="Doner", slug="doner")
        self.wrap = MenuItem.objects.create(category=doner, number=1, name="Classic doner", price=Decimal("8.50"))
        self.fries = MenuItem.objects.create(category=doner, number=2, name="Fries", price=Decimal("3.00"))

    def add(self, item, quantity=1):
        return self.client.post(reverse("add_to_cart", args=[item.id]), {"quantity": quantity})

    def test_add_to_cart_updates_total(self):
        self.add(self.wrap, 2)
        self.add(self.fries)
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.context["subtotal"], Decimal("20.00"))

    def test_quantity_zero_removes_item(self):
        self.add(self.wrap)
        self.client.post(reverse("update_cart", args=[self.wrap.id]), {"quantity": 0})
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.context["lines"], [])

    def test_unavailable_item_cannot_be_added(self):
        self.fries.is_available = False
        self.fries.save()
        response = self.add(self.fries)
        self.assertEqual(response.status_code, 404)

    def test_collection_checkout_creates_order(self):
        self.add(self.wrap, 2)
        response = self.client.post(reverse("checkout"), {"customer_name": "Sam", "phone": "07700 900123"})

        order = Order.objects.get()
        self.assertRedirects(response, reverse("order_detail", args=[order.reference]))
        self.assertEqual(order.order_type, "collection")
        self.assertEqual(order.total, Decimal("17.00"))
        self.assertEqual(order.items.get().quantity, 2)
        # cart is emptied after ordering
        self.assertEqual(self.client.session["cart"], {})

    def test_delivery_needs_address_and_adds_fee(self):
        self.add(self.wrap, 2)
        self.client.post(reverse("set_order_type"), {"order_type": "delivery"})

        response = self.client.post(reverse("checkout"), {"customer_name": "Sam", "phone": "07700 900123"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("address", response.context["form"].errors)

        self.client.post(reverse("checkout"), {
            "customer_name": "Sam", "phone": "07700 900123",
            "address": "1 Test Street", "postcode": "e1 0aa",
        })
        order = Order.objects.get()
        self.assertEqual(order.delivery_fee, Decimal("2.50"))
        self.assertEqual(order.total, Decimal("19.50"))
        self.assertEqual(order.postcode, "E1 0AA")

    def test_delivery_below_minimum_is_blocked(self):
        self.add(self.fries)  # £3.00 is under the £12 minimum
        self.client.post(reverse("set_order_type"), {"order_type": "delivery"})
        response = self.client.get(reverse("checkout"))
        self.assertRedirects(response, reverse("cart"))

    def test_price_comes_from_database_not_session(self):
        self.add(self.wrap)
        self.wrap.price = Decimal("9.00")
        self.wrap.save()
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.context["total"], Decimal("9.00"))

    def test_track_order_finds_order(self):
        order = Order.objects.create(customer_name="Sam", phone="07700900123", order_type="collection")
        response = self.client.get(reverse("track_order"), {"reference": order.reference.lower()})
        self.assertRedirects(response, reverse("order_detail", args=[order.reference]))

    def test_next_url_cannot_leave_the_site(self):
        response = self.client.post(
            reverse("add_to_cart", args=[self.wrap.id]),
            {"quantity": 1, "next": "https://evil.example.com/"},
        )
        self.assertRedirects(response, reverse("menu"))

from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Category, MenuItem


class MenuPageTests(TestCase):
    def test_home_and_menu_pages_load(self):
        call_command("seed_menu", stdout=StringIO())
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertContains(self.client.get(reverse("menu")), "Classic doner")

    def test_hidden_items_are_not_listed(self):
        cat = Category.objects.create(name="Sides", slug="sides")
        MenuItem.objects.create(category=cat, number=1, name="Onion rings", price=Decimal("3"), is_available=False)
        self.assertNotContains(self.client.get(reverse("menu")), "Onion rings")

    def test_seed_command_can_run_twice(self):
        call_command("seed_menu", stdout=StringIO())
        call_command("seed_menu", stdout=StringIO())
        self.assertEqual(MenuItem.objects.count(), 13)

    def test_seed_if_empty_keeps_admin_changes(self):
        call_command("seed_menu", stdout=StringIO())
        MenuItem.objects.filter(number=1).update(price=Decimal("9.99"))
        call_command("seed_menu", "--if-empty", stdout=StringIO())
        self.assertEqual(MenuItem.objects.get(number=1).price, Decimal("9.99"))


class DemoAdminTests(TestCase):
    def test_creates_admin_only_once(self):
        User = get_user_model()
        call_command("create_demo_admin", stdout=StringIO())
        call_command("create_demo_admin", stdout=StringIO())
        self.assertEqual(User.objects.filter(is_superuser=True).count(), 1)
        self.assertTrue(self.client.login(username="admin", password="admin12345"))

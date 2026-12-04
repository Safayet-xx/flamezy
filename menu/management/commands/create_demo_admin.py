"""
Creates an admin login for local testing, but only if there isn't one yet.

    python manage.py create_demo_admin

Username: admin   Password: admin12345
For your own machine only. Change the password before putting the site online.
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

USERNAME = "admin"
PASSWORD = "admin12345"


class Command(BaseCommand):
    help = "Create a demo admin user if no admin exists"

    def handle(self, *args, **options):
        User = get_user_model()
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write("Admin user already exists")
            return

        User.objects.create_superuser(username=USERNAME, email="", password=PASSWORD)
        self.stdout.write(self.style.SUCCESS(f"Created admin login: {USERNAME} / {PASSWORD}"))

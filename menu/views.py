from django.db.models import Prefetch
from django.shortcuts import render

from .models import Category, MenuItem


def home(request):
    featured = MenuItem.objects.filter(is_featured=True, is_available=True)[:6]
    return render(request, "menu/home.html", {"featured": featured})


def menu_list(request):
    available_items = MenuItem.objects.filter(is_available=True)
    categories = Category.objects.prefetch_related(
        Prefetch("items", queryset=available_items)
    )
    return render(request, "menu/menu.html", {"categories": categories})

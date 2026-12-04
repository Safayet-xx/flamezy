from django.contrib import admin

from .models import Category, MenuItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "position"]
    list_editable = ["position"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ["number", "name", "category", "price", "is_available", "is_featured"]
    list_display_links = ["name"]
    list_editable = ["price", "is_available", "is_featured"]
    list_filter = ["category", "is_available", "is_spicy", "is_vegetarian"]
    search_fields = ["name", "description"]

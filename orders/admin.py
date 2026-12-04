from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ["name", "price", "quantity", "line_total"]
    readonly_fields = ["name", "price", "quantity", "line_total"]
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["reference", "customer_name", "order_type", "status", "show_total", "created_at"]
    list_editable = ["status"]
    list_filter = ["status", "order_type", "created_at"]
    search_fields = ["reference", "customer_name", "phone"]
    readonly_fields = ["reference", "created_at", "show_total"]
    inlines = [OrderItemInline]

    @admin.display(description="Total")
    def show_total(self, order):
        return f"£{order.total}"

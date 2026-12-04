from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from menu.models import MenuItem

from .cart import MAX_QUANTITY, Cart
from .forms import CheckoutForm
from .models import Order, OrderItem


def _safe_next(request, fallback):
    """Send the user back where they came from, but only to pages on this site."""
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return next_url
    return fallback


def _read_quantity(request, default=1):
    try:
        return max(0, min(int(request.POST.get("quantity", default)), MAX_QUANTITY))
    except ValueError:
        return default


@require_POST
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    quantity = _read_quantity(request) or 1
    Cart(request).add(item.id, quantity)
    messages.success(request, f"Added {item.name} to your order.")
    return redirect(_safe_next(request, "menu"))


@require_POST
def update_cart(request, item_id):
    Cart(request).set_quantity(item_id, _read_quantity(request))
    return redirect("cart")


@require_POST
def set_order_type(request):
    Cart(request).set_order_type(request.POST.get("order_type"))
    return redirect(_safe_next(request, "cart"))


def cart_view(request):
    summary = Cart(request).summary()
    return render(request, "orders/cart.html", summary)


def checkout(request):
    cart = Cart(request)
    summary = cart.summary()

    if not summary["lines"]:
        messages.info(request, "Your order is empty. Add something from the menu first.")
        return redirect("menu")
    if summary["below_minimum"]:
        messages.error(request, f"Delivery orders need to be at least £{summary['min_delivery_order']}.")
        return redirect("cart")

    form = CheckoutForm(request.POST or None, order_type=cart.order_type)

    if request.method == "POST" and form.is_valid():
        # Save the order and its items together, or not at all
        with transaction.atomic():
            order = form.save(commit=False)
            order.order_type = cart.order_type
            order.delivery_fee = summary["delivery_fee"]
            order.save()
            for line in summary["lines"]:
                OrderItem.objects.create(
                    order=order,
                    menu_item=line["item"],
                    name=line["item"].name,
                    price=line["item"].price,
                    quantity=line["quantity"],
                )
        cart.clear()
        return redirect("order_detail", reference=order.reference)

    return render(request, "orders/checkout.html", {"form": form, **summary})


def order_detail(request, reference):
    order = get_object_or_404(Order, reference=reference.upper())
    return render(request, "orders/order_detail.html", {"order": order})


def track_order(request):
    reference = request.GET.get("reference", "").strip().upper()
    if reference:
        if Order.objects.filter(reference=reference).exists():
            return redirect("order_detail", reference=reference)
        messages.error(request, f"No order found with the code {reference}. Check the code and try again.")
    return render(request, "orders/track.html", {"reference": reference})

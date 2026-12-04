from django.conf import settings

from .cart import Cart


def shop_info(request):
    """Makes the shop details and cart count available in every template."""
    cart = Cart(request)
    return {
        "shop": settings.SHOP,
        "cart_count": cart.count(),
        "current_order_type": cart.order_type,
    }

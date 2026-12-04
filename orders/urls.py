from django.urls import path

from . import views

urlpatterns = [
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),
    path("cart/order-type/", views.set_order_type, name="set_order_type"),
    path("checkout/", views.checkout, name="checkout"),
    path("track/", views.track_order, name="track_order"),
    path("order/<str:reference>/", views.order_detail, name="order_detail"),
]

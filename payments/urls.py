from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('buy/car/<int:car_id>/', views.buy_car, name='buy_car'),
    path('buy/spare-part/<int:part_id>/', views.buy_spare_part, name='buy_spare_part'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/car/<int:car_id>/', views.add_to_cart_car, name='add_to_cart_car'),
    path('cart/add/spare-part/<int:part_id>/', views.add_to_cart_spare_part, name='add_to_cart_spare_part'),
    path('cart/remove/item/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('cart/checkout/', views.checkout_cart, name='checkout_cart'),
    path('orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('purchases/', views.my_purchases, name='my_purchases'),
    path('purchase/<int:purchase_id>/', views.purchase_detail, name='purchase_detail'),
    path('daraja/callback/', views.daraja_callback, name='daraja_callback'),
]


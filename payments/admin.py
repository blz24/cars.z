from django.contrib import admin

from .models import (
    Cart,
    CartItem,
    CartPaymentTransaction,
    CartPurchase,
    CartPurchaseItem,
    Order,
    PaymentTransaction,
)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'item_type', 'buyer', 'seller', 'quantity', 'amount', 'currency', 'status', 'created_at')
    list_filter = ('item_type', 'status', 'created_at')
    search_fields = ('buyer__username', 'seller__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order',
        'merchant_request_id',
        'checkout_request_id',
        'phone_number',
        'status',
        'result_code',
        'result_desc',
        'created_at',
    )
    list_filter = ('status', 'result_code', 'created_at')
    search_fields = ('order__id', 'merchant_request_id', 'checkout_request_id', 'phone_number')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'created_at', 'updated_at')
    search_fields = ('buyer__username', 'buyer__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'item_type', 'quantity', 'unit_price', 'counterparty', 'added_at')
    list_filter = ('item_type', 'added_at')
    search_fields = ('counterparty__username', 'car__model', 'spare_part__name')
    readonly_fields = ('added_at',)


@admin.register(CartPurchase)
class CartPurchaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'phone_number', 'total_amount', 'currency', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('buyer__username', 'buyer__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartPurchaseItem)
class CartPurchaseItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'purchase', 'item_type', 'quantity', 'unit_price', 'total_price', 'counterparty')
    list_filter = ('item_type',)
    search_fields = ('counterparty__username', 'car__model', 'spare_part__name')


@admin.register(CartPaymentTransaction)
class CartPaymentTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'purchase',
        'merchant_request_id',
        'checkout_request_id',
        'phone_number',
        'status',
        'result_code',
        'result_desc',
        'created_at',
    )
    list_filter = ('status', 'result_code', 'created_at')
    search_fields = ('purchase__id', 'merchant_request_id', 'checkout_request_id', 'phone_number')
    readonly_fields = ('created_at', 'updated_at')


from django.contrib import admin
from .models import SpareParts, SpareParts_Shop


@admin.register(SpareParts)
class SparePartsAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'price', 'stock', 'vendor', 'created_at')
    list_filter = ('category', 'brand', 'created_at')
    search_fields = ('name', 'brand', 'vendor__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SpareParts_Shop)
class SparePartsShopAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'vendor', 'location', 'created_at')
    list_filter = ('location', 'created_at')
    search_fields = ('shop_name', 'vendor__username')
    readonly_fields = ('created_at', 'updated_at')

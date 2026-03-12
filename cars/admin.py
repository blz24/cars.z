from django.contrib import admin
from .models import Car, CarReview, FavoriteCar


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'model', 'year', 'price', 'seller', 'is_sold', 'created_at')
    list_filter = ('brand', 'year', 'condition', 'is_sold', 'created_at')
    search_fields = ('name', 'brand', 'model', 'seller__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CarReview)
class CarReviewAdmin(admin.ModelAdmin):
    list_display = ('car', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('car__name', 'reviewer__username')


@admin.register(FavoriteCar)
class FavoriteCarAdmin(admin.ModelAdmin):
    list_display = ('user', 'car', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'car__name')

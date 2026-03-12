from django.contrib import admin
from .models import Mechanic, MechanicReview


@admin.register(Mechanic)
class MechanicAdmin(admin.ModelAdmin):
    list_display = ('garage_name', 'user', 'location', 'rating', 'experience_years', 'created_at')
    list_filter = ('rating', 'location', 'created_at')
    search_fields = ('garage_name', 'user__username', 'location')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(MechanicReview)
class MechanicReviewAdmin(admin.ModelAdmin):
    list_display = ('mechanic', 'reviewer', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('mechanic__garage_name', 'reviewer__username')

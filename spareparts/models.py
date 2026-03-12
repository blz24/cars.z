from django.db import models
from django.contrib.auth.models import User


class SpareParts(models.Model):
    CATEGORY_CHOICES = (
        ('engine', 'Engine Parts'),
        ('transmission', 'Transmission'),
        ('suspension', 'Suspension'),
        ('brakes', 'Brakes'),
        ('electrical', 'Electrical'),
        ('interior', 'Interior'),
        ('exterior', 'Exterior'),
        ('other', 'Other'),
    )
    
    vendor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='spare_parts')
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    brand = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    stock = models.IntegerField(default=0)
    image = models.ImageField(upload_to='spareparts/')
    contact_phone = models.CharField(max_length=15, blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.brand}"


class SpareParts_Shop(models.Model):
    vendor = models.OneToOneField(User, on_delete=models.CASCADE, related_name='spare_parts_shop')
    shop_name = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    website = models.URLField(blank=True, null=True)
    logo = models.ImageField(upload_to='shop_logos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.shop_name

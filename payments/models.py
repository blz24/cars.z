import decimal

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class Order(models.Model):
    ITEM_TYPE_CHOICES = (
        ('car', 'Car'),
        ('spare_part', 'Spare Part'),
    )

    buyer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='orders_as_buyer'
    )
    seller = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='orders_as_seller'
    )

    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES)

    # Exactly one of `car` or `spare_part` should be set.
    car = models.ForeignKey('cars.Car', on_delete=models.SET_NULL, null=True, blank=True)
    spare_part = models.ForeignKey(
        'spareparts.SpareParts', on_delete=models.SET_NULL, null=True, blank=True
    )

    # Spare-part orders support quantity; car orders are always 1.
    quantity = models.PositiveIntegerField(default=1)

    # Amount in minor units is not used here; Daraja expects whole KES, so
    # we keep decimals and convert when calling STK Push.
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='KES')

    status = models.CharField(
        max_length=20,
        choices=(
            ('pending', 'Pending'),
            ('stk_initiated', 'STK Push Initiated'),
            ('paid', 'Paid'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
        ),
        default='pending',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        if self.item_type == 'car' and self.car_id:
            label = f"{self.car.year} {self.car.brand} {self.car.model}"
        elif self.item_type == 'spare_part' and self.spare_part_id:
            label = f"{self.spare_part.brand} {self.spare_part.name}"
        else:
            label = "Order Item"
        return f"Order #{self.id} ({label})"

    @property
    def amount_kes_int(self) -> int:
        # Daraja STK Push expects a whole number amount.
        if self.amount is None:
            return 0
        return int(self.amount.quantize(decimal.Decimal('1'), rounding=decimal.ROUND_HALF_UP))


class PaymentTransaction(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')

    # Daraja identifiers
    merchant_request_id = models.CharField(max_length=100, unique=True)
    checkout_request_id = models.CharField(max_length=100, null=True, blank=True)

    phone_number = models.CharField(max_length=20)

    result_code = models.IntegerField(null=True, blank=True)
    result_desc = models.CharField(max_length=255, null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    paid_at = models.DateTimeField(null=True, blank=True)

    # Store raw callback payload for debugging/auditing.
    callback_payload = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def mark_success(self):
        self.status = 'success'
        self.result_code = self.result_code if self.result_code is not None else 0
        if not self.paid_at:
            self.paid_at = timezone.now()
        self.save(update_fields=['status', 'result_code', 'paid_at', 'updated_at'])

    def mark_failed(self):
        self.status = 'failed'
        self.save(update_fields=['status', 'updated_at'])


class Cart(models.Model):
    buyer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Cart for {self.buyer.username}"


class CartItem(models.Model):
    ITEM_TYPE_CHOICES = (
        ('car', 'Car'),
        ('spare_part', 'Spare Part'),
    )

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES)

    # Exactly one of `car` or `spare_part` should be set.
    car = models.ForeignKey('cars.Car', on_delete=models.CASCADE, null=True, blank=True)
    spare_part = models.ForeignKey(
        'spareparts.SpareParts', on_delete=models.CASCADE, null=True, blank=True
    )

    quantity = models.PositiveIntegerField(default=1)

    # Snapshot price at add-time (so checkout amount is predictable).
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)

    # Counterparty for chat: car.seller or spare_part.vendor
    counterparty = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_item_counterparties')

    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        if self.item_type == 'car' and self.car_id:
            return f"{self.car.year} {self.car.brand} {self.car.model} in {self.cart}"
        if self.item_type == 'spare_part' and self.spare_part_id:
            return f"{self.spare_part.brand} {self.spare_part.name} in {self.cart}"
        return f"CartItem #{self.id}"

    @property
    def total_price(self) -> decimal.Decimal:
        return self.unit_price * self.quantity


class CartPurchase(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('stk_initiated', 'STK Push Initiated'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    )

    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_purchases')
    phone_number = models.CharField(max_length=20)

    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='KES')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"CartPurchase #{self.id} ({self.status})"

    @property
    def total_amount_kes_int(self) -> int:
        if self.total_amount is None:
            return 0
        return int(self.total_amount.quantize(decimal.Decimal('1'), rounding=decimal.ROUND_HALF_UP))


class CartPurchaseItem(models.Model):
    ITEM_TYPE_CHOICES = (
        ('car', 'Car'),
        ('spare_part', 'Spare Part'),
    )

    purchase = models.ForeignKey(CartPurchase, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE_CHOICES)

    car = models.ForeignKey('cars.Car', on_delete=models.SET_NULL, null=True, blank=True)
    spare_part = models.ForeignKey('spareparts.SpareParts', on_delete=models.SET_NULL, null=True, blank=True)

    quantity = models.PositiveIntegerField(default=1)

    # Snapshot price at add-time.
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    counterparty = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchase_item_counterparties')

    def __str__(self) -> str:
        if self.item_type == 'car' and self.car_id:
            return f"Car item in {self.purchase}"
        if self.item_type == 'spare_part' and self.spare_part_id:
            return f"Spare part item in {self.purchase}"
        return f"PurchaseItem #{self.id}"


class CartPaymentTransaction(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )

    purchase = models.OneToOneField(
        CartPurchase, on_delete=models.CASCADE, related_name='payment'
    )

    merchant_request_id = models.CharField(max_length=100, unique=True)
    checkout_request_id = models.CharField(max_length=100, null=True, blank=True)

    phone_number = models.CharField(max_length=20)

    result_code = models.IntegerField(null=True, blank=True)
    result_desc = models.CharField(max_length=255, null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    paid_at = models.DateTimeField(null=True, blank=True)

    callback_payload = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def mark_success(self):
        self.status = 'success'
        self.result_code = self.result_code if self.result_code is not None else 0
        if not self.paid_at:
            self.paid_at = timezone.now()
        self.save(update_fields=['status', 'result_code', 'paid_at', 'updated_at'])

    def mark_failed(self):
        self.status = 'failed'
        self.save(update_fields=['status', 'updated_at'])


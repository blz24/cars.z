import base64
import json
import urllib.parse
import urllib.request
from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt

from accounts.models import UserProfile
from cars.models import Car
from messaging.models import ChatMessage, Conversation
from spareparts.models import SpareParts

from .forms import BuyCarForm, BuySparePartForm, CheckoutCartForm
from .models import (
    Cart,
    CartItem,
    CartPaymentTransaction,
    CartPurchase,
    CartPurchaseItem,
    Order,
    PaymentTransaction,
)


ALLOWED_USER_TYPES = {'buyer', 'mechanic', 'seller', 'spare_parts_vendor'}


def _require_user_type(user: User, user_type: str) -> None:
    profile = getattr(user, 'profile', None)
    if not profile:
        raise ValueError("User profile is missing.")
    if profile.user_type != user_type:
        raise ValueError(f"Only {user_type} users can perform this action.")


def _get_buyer_phone(user: User) -> str | None:
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        return None
    return profile.phone


def _get_daraja_env() -> str:
    return getattr(settings, 'DARAJA_ENVIRONMENT', 'sandbox').lower()


def _daraja_base_url() -> str:
    env = _get_daraja_env()
    if env == 'production':
        return getattr(settings, 'DARAJA_PRODUCTION_BASE_URL', 'https://api.safaricom.co.ke')
    return getattr(settings, 'DARAJA_SANDBOX_BASE_URL', 'https://sandbox.safaricom.co.ke')


def _get_daraja_setting(name: str) -> str:
    value = getattr(settings, name, None)
    if not value:
        raise ValueError(f"Missing required Daraja setting: {name}")
    return str(value)


def _get_access_token() -> str:
    consumer_key = _get_daraja_setting('DARAJA_CONSUMER_KEY')
    consumer_secret = _get_daraja_setting('DARAJA_CONSUMER_SECRET')
    base_url = _daraja_base_url()

    url = base_url + '/oauth/v1/generate?' + urllib.parse.urlencode({'grant_type': 'client_credentials'})
    basic = base64.b64encode(f"{consumer_key}:{consumer_secret}".encode()).decode()

    req = urllib.request.Request(url, method='GET')
    req.add_header('Authorization', f'Basic {basic}')
    req.add_header('Content-Type', 'application/json')

    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode('utf-8')
        data = json.loads(body)
    token = data.get('access_token')
    if not token:
        raise ValueError('Daraja token response missing access_token')
    return token


def _stk_password(timestamp: str) -> str:
    shortcode = _get_daraja_setting('DARAJA_SHORTCODE')
    passkey = _get_daraja_setting('DARAJA_PASSKEY')
    raw = f"{shortcode}{passkey}{timestamp}"
    return base64.b64encode(raw.encode()).decode()


def _initiate_stk_push(order: Order, phone_number: str) -> PaymentTransaction:
    import datetime

    token = _get_access_token()
    shortcode = _get_daraja_setting('DARAJA_SHORTCODE')
    callback_url = _get_daraja_setting('DARAJA_CALLBACK_URL')
    transaction_type = getattr(settings, 'DARAJA_TRANSACTION_TYPE', 'CustomerBuyGoodsOnline')

    amount_int = order.amount_kes_int
    if amount_int <= 0:
        raise ValueError('Order amount must be > 0 to initiate STK Push')

    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    password = _stk_password(timestamp)

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": transaction_type,
        "Amount": amount_int,
        "PartyA": phone_number,
        "PartyB": shortcode,
        "PhoneNumber": phone_number,
        "CallBackURL": callback_url,
        "AccountReference": str(order.id),
        "TransactionDesc": f"Order {order.id} payment",
    }

    base_url = _daraja_base_url()
    process_url = base_url + '/mpesa/stkpush/v1/processrequest'

    req = urllib.request.Request(
        process_url,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        },
        method='POST',
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode('utf-8')
        data = json.loads(body)

    merchant_request_id = data.get('MerchantRequestID')
    checkout_request_id = data.get('CheckoutRequestID')
    if not merchant_request_id:
        raise ValueError('Daraja response missing MerchantRequestID')

    response_code = data.get('ResponseCode')
    try:
        response_code_int = int(response_code) if response_code is not None else None
    except (TypeError, ValueError):
        response_code_int = None
    response_desc = data.get('ResponseDescription')

    # ResponseCode/ResponseDescription tell you whether STK push request was accepted.
    payment = PaymentTransaction.objects.create(
        order=order,
        phone_number=phone_number,
        merchant_request_id=str(merchant_request_id),
        checkout_request_id=checkout_request_id,
        result_code=response_code_int,
        result_desc=response_desc,
        status='pending',
    )

    order.status = 'stk_initiated'
    order.save(update_fields=['status', 'updated_at'])
    return payment


def _initiate_stk_push_cart_purchase(purchase: CartPurchase, phone_number: str) -> CartPaymentTransaction:
    import datetime

    token = _get_access_token()
    shortcode = _get_daraja_setting('DARAJA_SHORTCODE')
    callback_url = _get_daraja_setting('DARAJA_CALLBACK_URL')
    transaction_type = getattr(settings, 'DARAJA_TRANSACTION_TYPE', 'CustomerBuyGoodsOnline')

    amount_int = purchase.total_amount_kes_int
    if amount_int <= 0:
        raise ValueError('CartPurchase amount must be > 0 to initiate STK Push')

    timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    password = _stk_password(timestamp)

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": transaction_type,
        "Amount": amount_int,
        "PartyA": phone_number,
        "PartyB": shortcode,
        "PhoneNumber": phone_number,
        "CallBackURL": callback_url,
        "AccountReference": f"CP{purchase.id}",
        "TransactionDesc": f"CartPurchase {purchase.id} payment",
    }

    base_url = _daraja_base_url()
    process_url = base_url + '/mpesa/stkpush/v1/processrequest'

    req = urllib.request.Request(
        process_url,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        },
        method='POST',
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode('utf-8')
        data = json.loads(body)

    merchant_request_id = data.get('MerchantRequestID')
    checkout_request_id = data.get('CheckoutRequestID')
    if not merchant_request_id:
        raise ValueError('Daraja response missing MerchantRequestID')

    response_code = data.get('ResponseCode')
    try:
        response_code_int = int(response_code) if response_code is not None else None
    except (TypeError, ValueError):
        response_code_int = None

    response_desc = data.get('ResponseDescription')

    payment = CartPaymentTransaction.objects.create(
        purchase=purchase,
        phone_number=phone_number,
        merchant_request_id=str(merchant_request_id),
        checkout_request_id=checkout_request_id,
        result_code=response_code_int,
        result_desc=response_desc,
        status='pending',
    )

    purchase.status = 'stk_initiated'
    purchase.save(update_fields=['status', 'updated_at'])
    return payment


def _get_or_create_conversation(user_a: User, user_b: User) -> Conversation:
    # Optimize: a conversation must include *both* users.
    qs = Conversation.objects.filter(participants=user_a).filter(participants=user_b).distinct()
    conversation = qs.first()
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(user_a, user_b)
    return conversation


def _create_order_chat_notice(order: Order, sender: User, text: str) -> None:
    conversation = _get_or_create_conversation(order.buyer, order.seller)
    ChatMessage.objects.create(conversation=conversation, sender=sender, message=text)
    # conversation.updated_at auto-updates on save in messaging view; here we explicitly touch it.
    conversation.save(update_fields=['updated_at'])


def _get_or_create_cart(buyer: User) -> Cart:
    cart, _ = Cart.objects.get_or_create(buyer=buyer)
    return cart


def _create_purchase_chat_notice(purchase: CartPurchase, sender: User, text: str) -> None:
    counterparties = (
        purchase.items.values_list('counterparty_id', flat=True).distinct()
    )
    for counterparty_id in counterparties:
        receiver = User.objects.filter(pk=counterparty_id).first()
        if not receiver:
            continue
        conversation = _get_or_create_conversation(purchase.buyer, receiver)
        ChatMessage.objects.create(conversation=conversation, sender=sender, message=text)
        conversation.save(update_fields=['updated_at'])


@login_required(login_url='accounts:login')
def cart_detail(request: HttpRequest) -> HttpResponse:
    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    cart = _get_or_create_cart(request.user)
    items = cart.items.select_related('car', 'spare_part', 'counterparty').all()

    total = Decimal('0.00')
    for item in items:
        total += (item.unit_price * item.quantity)

    form = CheckoutCartForm(initial={'phone': _get_buyer_phone(request.user) or ''})

    return render(
        request,
        'payments/cart_detail.html',
        {'cart': cart, 'items': items, 'total_amount': total, 'form': form},
    )


@login_required(login_url='accounts:login')
def add_to_cart_car(request: HttpRequest, car_id: int) -> HttpResponse:
    car = get_object_or_404(Car, pk=car_id)

    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    if car.is_sold:
        messages.error(request, 'This car is already sold.')
        return redirect('cars:car_detail', pk=car.id)

    cart = _get_or_create_cart(request.user)
    existing = CartItem.objects.filter(cart=cart, item_type='car', car=car).first()
    if existing:
        messages.info(request, 'This car is already in your cart.')
        return redirect('payments:cart_detail')

    CartItem.objects.create(
        cart=cart,
        item_type='car',
        car=car,
        quantity=1,
        unit_price=car.price,
        counterparty=car.seller,
    )
    messages.success(request, 'Car added to cart.')
    return redirect('payments:cart_detail')


@login_required(login_url='accounts:login')
def add_to_cart_spare_part(request: HttpRequest, part_id: int) -> HttpResponse:
    part = get_object_or_404(SpareParts, pk=part_id)

    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    if part.stock <= 0:
        messages.error(request, 'This spare part is out of stock.')
        return redirect('spareparts:spare_parts_detail', pk=part.id)

    cart = _get_or_create_cart(request.user)
    item = CartItem.objects.filter(cart=cart, item_type='spare_part', spare_part=part).first()

    next_qty = 1 if not item else item.quantity + 1
    if next_qty > part.stock:
        messages.error(request, f'Cannot add more. Available stock: {part.stock}')
        return redirect('payments:cart_detail')

    if item:
        item.quantity = next_qty
        item.unit_price = part.price  # refresh unit price snapshot for the cart item
        item.counterparty = part.vendor
        item.save(update_fields=['quantity', 'unit_price', 'counterparty'])
    else:
        CartItem.objects.create(
            cart=cart,
            item_type='spare_part',
            spare_part=part,
            quantity=1,
            unit_price=part.price,
            counterparty=part.vendor,
        )

    messages.success(request, 'Spare part added to cart.')
    return redirect('payments:cart_detail')


@login_required(login_url='accounts:login')
def remove_cart_item(request: HttpRequest, item_id: int) -> HttpResponse:
    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    item = get_object_or_404(CartItem, pk=item_id, cart__buyer=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('payments:cart_detail')


@login_required(login_url='accounts:login')
def checkout_cart(request: HttpRequest) -> HttpResponse:
    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    cart = _get_or_create_cart(request.user)
    items = list(cart.items.select_related('car', 'spare_part', 'counterparty').all())
    if not items:
        messages.error(request, 'Your cart is empty.')
        return redirect('payments:cart_detail')

    if request.method != 'POST':
        return redirect('payments:cart_detail')

    form = CheckoutCartForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Please enter a valid phone number.')
        return redirect('payments:cart_detail')

    phone = form.cleaned_data['phone'].strip()

    total = Decimal('0.00')
    for item in items:
        total += (item.unit_price * item.quantity)

    with transaction.atomic():
        # Validate again at checkout time.
        for item in items:
            if item.item_type == 'car' and item.car and item.car.is_sold:
                messages.error(request, 'One of the cars in your cart is already sold.')
                return redirect('payments:cart_detail')
            if item.item_type == 'spare_part' and item.spare_part and item.spare_part.stock < item.quantity:
                messages.error(
                    request,
                    f'Not enough stock for {item.spare_part.name}. Available: {item.spare_part.stock}',
                )
                return redirect('payments:cart_detail')

        # Reserve spare-part stock now, before initiating STK.
        reserved_parts: list[SpareParts] = []
        for item in items:
            if item.item_type == 'spare_part' and item.spare_part:
                part = item.spare_part
                part.stock = part.stock - item.quantity
                part.save(update_fields=['stock'])
                reserved_parts.append(part)

        purchase = CartPurchase.objects.create(
            buyer=request.user,
            phone_number=phone,
            total_amount=total,
            currency='KES',
            status='pending',
        )

        for item in items:
            CartPurchaseItem.objects.create(
                purchase=purchase,
                item_type=item.item_type,
                car=item.car,
                spare_part=item.spare_part,
                quantity=item.quantity,
                unit_price=item.unit_price,
                total_price=item.unit_price * item.quantity,
                counterparty=item.counterparty,
            )

        try:
            _initiate_stk_push_cart_purchase(purchase, phone)
        except Exception as exc:
            # Restore stock if STK initiation failed.
            for item in items:
                if item.item_type == 'spare_part' and item.spare_part:
                    item.spare_part.stock = item.spare_part.stock + item.quantity
                    item.spare_part.save(update_fields=['stock'])
            purchase.status = 'failed'
            purchase.save(update_fields=['status', 'updated_at'])
            messages.error(request, f'Daraja STK push failed: {exc}')
            return redirect('payments:purchase_detail', purchase_id=purchase.id)

        # Notify all counterparties.
        _create_purchase_chat_notice(
            purchase=purchase,
            sender=request.user,
            text=f"I initiated a Daraja payment for my cart (Purchase #{purchase.id}). Please coordinate with me.",
        )

        # Clear cart after STK initiation.
        cart.items.all().delete()

    messages.success(request, 'STK push initiated. Approve payment on your phone.')
    return redirect('payments:purchase_detail', purchase_id=purchase.id)


@login_required(login_url='accounts:login')
def purchase_detail(request: HttpRequest, purchase_id: int) -> HttpResponse:
    purchase = get_object_or_404(CartPurchase, pk=purchase_id)
    allowed = purchase.buyer_id == request.user.id or purchase.items.filter(counterparty_id=request.user.id).exists()
    if not allowed:
        messages.error(request, 'You do not have permission to view this purchase.')
        return redirect('home')

    payment = getattr(purchase, 'payment', None)
    return render(
        request,
        'payments/purchase_detail.html',
        {'purchase': purchase, 'payment': payment},
    )


@login_required(login_url='accounts:login')
def my_purchases(request: HttpRequest) -> HttpResponse:
    try:
        _require_user_type(request.user, request.user.profile.user_type)
    except ValueError:
        # For robustness: allow if profile exists, otherwise deny.
        messages.error(request, 'You do not have permission to view purchases.')
        return redirect('home')

    purchases = CartPurchase.objects.filter(buyer=request.user) | CartPurchase.objects.filter(
        items__counterparty=request.user
    )
    purchases = purchases.select_related('buyer').order_by('-created_at').distinct()
    return render(request, 'payments/my_purchases.html', {'purchases': purchases})


@login_required(login_url='accounts:login')
def buy_car(request: HttpRequest, car_id: int) -> HttpResponse:
    car = get_object_or_404(Car, pk=car_id)

    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    if car.is_sold:
        messages.error(request, 'This car has already been sold.')
        return redirect('cars:car_list')

    initial_phone = _get_buyer_phone(request.user) or ''

    if request.method == 'POST':
        form = BuyCarForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone'].strip()

            with transaction.atomic():
                order = Order.objects.create(
                    buyer=request.user,
                    seller=car.seller,
                    item_type='car',
                    car=car,
                    quantity=1,
                    amount=car.price,
                    currency='KES',
                    status='pending',
                )

                try:
                    payment = _initiate_stk_push(order, phone)
                except Exception as exc:
                    order.status = 'failed'
                    order.save(update_fields=['status', 'updated_at'])
                    messages.error(request, f"Daraja STK push failed: {exc}")
                    return redirect('payments:order_detail', order_id=order.id)

            _create_order_chat_notice(
                order=order,
                sender=request.user,
                text=f"I initiated a Daraja payment for this car (Order #{order.id}). Please coordinate with me.",
            )

            messages.success(request, 'STK push initiated. Approve payment on your phone.')
            return redirect('payments:order_detail', order_id=order.id)
    else:
        form = BuyCarForm(initial={'phone': initial_phone})

    return render(request, 'payments/buy_car.html', {'car': car, 'form': form})


@login_required(login_url='accounts:login')
def buy_spare_part(request: HttpRequest, part_id: int) -> HttpResponse:
    part = get_object_or_404(SpareParts, pk=part_id)

    try:
        _require_user_type(request.user, 'buyer')
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('home')

    initial_phone = _get_buyer_phone(request.user) or ''

    if request.method == 'POST':
        form = BuySparePartForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone'].strip()
            quantity = int(form.cleaned_data['quantity'])

            if quantity <= 0:
                messages.error(request, 'Quantity must be at least 1.')
                return redirect('payments:buy_spare_part', part_id=part.id)

            if part.stock < quantity:
                messages.error(request, f'Not enough stock. Available stock: {part.stock}')
                return redirect('payments:buy_spare_part', part_id=part.id)

            unit_price = Decimal(part.price)
            amount = (unit_price * quantity).quantize(Decimal('0.01'))

            with transaction.atomic():
                order = Order.objects.create(
                    buyer=request.user,
                    seller=part.vendor,
                    item_type='spare_part',
                    spare_part=part,
                    quantity=quantity,
                    amount=amount,
                    currency='KES',
                    status='pending',
                )

                # Reserve stock immediately to avoid overselling.
                part.stock = part.stock - quantity
                part.save(update_fields=['stock'])

                try:
                    _initiate_stk_push(order, phone)
                except Exception as exc:
                    order.status = 'failed'
                    order.save(update_fields=['status', 'updated_at'])
                    # Restore reserved stock.
                    part.stock = part.stock + quantity
                    part.save(update_fields=['stock'])
                    messages.error(request, f"Daraja STK push failed: {exc}")
                    return redirect('payments:order_detail', order_id=order.id)

            _create_order_chat_notice(
                order=order,
                sender=request.user,
                text=f"I initiated a Daraja payment for spare parts (Order #{order.id}). Please coordinate with me.",
            )

            messages.success(request, 'STK push initiated. Approve payment on your phone.')
            return redirect('payments:order_detail', order_id=order.id)
    else:
        form = BuySparePartForm(initial={'phone': initial_phone, 'quantity': 1})
        form.fields['quantity'].max_value = part.stock if part.stock > 0 else 1

    return render(request, 'payments/buy_spare_part.html', {'part': part, 'form': form})


@login_required(login_url='accounts:login')
def order_detail(request: HttpRequest, order_id: int) -> HttpResponse:
    order = get_object_or_404(Order, pk=order_id)
    if request.user not in {order.buyer, order.seller}:
        messages.error(request, 'You do not have permission to view this order.')
        return redirect('home')

    payment = getattr(order, 'payment', None)
    return render(
        request,
        'payments/order_detail.html',
        {'order': order, 'payment': payment},
    )


@login_required(login_url='accounts:login')
def my_orders(request: HttpRequest) -> HttpResponse:
    orders = Order.objects.filter(buyer=request.user) | Order.objects.filter(seller=request.user)
    orders = orders.select_related('buyer', 'seller').order_by('-created_at').distinct()
    return render(request, 'payments/orders_list.html', {'orders': orders})


@csrf_exempt
def daraja_callback(request: HttpRequest) -> HttpResponse:
    if request.method != 'POST':
        return HttpResponse(status=405)

    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        return HttpResponse(status=400)

    body = payload.get('Body', {})
    callback = body.get('stkCallback', {})

    result_code = callback.get('ResultCode')
    result_desc = callback.get('ResultDesc')

    merchant_request_id = callback.get('MerchantRequestID')
    checkout_request_id = callback.get('CheckoutRequestID')

    try:
        result_code_int = int(result_code) if result_code is not None else None
    except (TypeError, ValueError):
        result_code_int = None

    # Find matching payment transaction: either a single-item Order or a bulk CartPurchase.
    order_payment: PaymentTransaction | None = None
    cart_payment: CartPaymentTransaction | None = None

    if merchant_request_id:
        order_payment = PaymentTransaction.objects.select_related(
            'order', 'order__car', 'order__spare_part'
        ).filter(merchant_request_id=str(merchant_request_id)).first()
        if not order_payment:
            cart_payment = CartPaymentTransaction.objects.select_related('purchase').filter(
                merchant_request_id=str(merchant_request_id)
            ).first()

    if not order_payment and not cart_payment and checkout_request_id:
        order_payment = PaymentTransaction.objects.select_related('order').filter(
            checkout_request_id=str(checkout_request_id)
        ).first()
        if not order_payment:
            cart_payment = CartPaymentTransaction.objects.select_related('purchase').filter(
                checkout_request_id=str(checkout_request_id)
            ).first()

    if not order_payment and not cart_payment:
        # Unknown transaction: still acknowledge to Daraja.
        return HttpResponse(status=200)

    if order_payment:
        order = order_payment.order
        if order.status == 'paid' or (order.status == 'failed' and (result_code_int or -1) != 0):
            return HttpResponse(status=200)

        order_payment.result_code = result_code_int
        order_payment.result_desc = result_desc
        order_payment.callback_payload = json.dumps(payload)

        if result_code_int == 0:
            order_payment.mark_success()
            order.status = 'paid'
            order.save(update_fields=['status', 'updated_at'])

            if order.car_id and order.car:
                order.car.is_sold = True
                order.car.save(update_fields=['is_sold'])

            # Notify seller via chat.
            _create_order_chat_notice(
                order=order,
                sender=order.buyer,
                text=f"Payment successful for Order #{order.id}. Let's coordinate delivery.",
            )
        else:
            order_payment.mark_failed()
            # Restore reserved stock if it was a spare part order.
            if order.spare_part_id and order.spare_part:
                order.spare_part.stock = order.spare_part.stock + order.quantity
                order.spare_part.save(update_fields=['stock'])

            order.status = 'failed'
            order.save(update_fields=['status', 'updated_at'])

            _create_order_chat_notice(
                order=order,
                sender=order.buyer,
                text=f"Payment failed for Order #{order.id}. Please try again or contact me.",
            )

        return HttpResponse(status=200)

    # Bulk cart purchase callback.
    purchase = cart_payment.purchase
    if purchase.status == 'paid' or (purchase.status == 'failed' and (result_code_int or -1) != 0):
        return HttpResponse(status=200)

    cart_payment.result_code = result_code_int
    cart_payment.result_desc = result_desc
    cart_payment.callback_payload = json.dumps(payload)

    if result_code_int == 0:
        cart_payment.mark_success()
        purchase.status = 'paid'
        purchase.save(update_fields=['status', 'updated_at'])

        # Mark cars as sold; spare parts were already reserved at checkout.
        for item in purchase.items.select_related('car', 'spare_part').all():
            if item.item_type == 'car' and item.car_id and item.car:
                item.car.is_sold = True
                item.car.save(update_fields=['is_sold'])

        _create_purchase_chat_notice(
            purchase=purchase,
            sender=purchase.buyer,
            text=f"Payment successful for Purchase #{purchase.id}. Let's coordinate delivery.",
        )
    else:
        cart_payment.mark_failed()
        # Restore reserved spare-part stock.
        for item in purchase.items.select_related('car', 'spare_part').all():
            if item.item_type == 'spare_part' and item.spare_part_id and item.spare_part:
                item.spare_part.stock = item.spare_part.stock + item.quantity
                item.spare_part.save(update_fields=['stock'])

        purchase.status = 'failed'
        purchase.save(update_fields=['status', 'updated_at'])

        _create_purchase_chat_notice(
            purchase=purchase,
            sender=purchase.buyer,
            text=f"Payment failed for Purchase #{purchase.id}. Please try again or contact me.",
        )

    return HttpResponse(status=200)


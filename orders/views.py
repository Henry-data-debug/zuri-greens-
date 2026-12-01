from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from orders.models import Order, OrderItem, CartItem
from flowers.models import Flower
from .forms import CustomizationForm


def _get_active_user(request):
    if request.user.is_authenticated:
        return request.user
    if not request.session.session_key:
        request.session.create()
    username = f"guest_{request.session.session_key[:24]}"
    User = get_user_model()
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_unusable_password()
        user.save(update_fields=['password'])
    return user


def add_to_cart(request, flower_id):
    user = _get_active_user(request)
    flower = get_object_or_404(Flower, id=flower_id)
    cart_item, created = CartItem.objects.get_or_create(user=user, flower=flower)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart')


def remove_from_cart(request, item_id):
    user = _get_active_user(request)
    item = get_object_or_404(CartItem, id=item_id, user=user)
    item.delete()
    return redirect('cart')


def cart(request):
    user = _get_active_user(request)
    items = CartItem.objects.filter(user=user)
    if request.method == 'POST':
        for item in items:
            qty_field = f'quantity_{item.id}'
            new_qty = int(request.POST.get(qty_field, item.quantity))
            if new_qty != item.quantity:
                item.quantity = new_qty
                item.save()
        return redirect('cart')
    total = sum(item.total_price() for item in items)
    return render(request, 'orders/cart.html', {'items': items, 'total': total})


def checkout(request, order_id=None):
    user = _get_active_user(request)
    if order_id:
        order = get_object_or_404(Order, id=order_id, user=user)
    else:
        items = CartItem.objects.filter(user=user)
        if not items:
            return redirect('cart')
        if request.method == 'POST':
            address = request.POST.get('address')
            order = Order.objects.create(user=user, delivery_address=address)
            for item in items:
                OrderItem.objects.create(order=order, flower=item.flower, quantity=item.quantity)
            items.delete()
            return redirect('customize_order', order_id=order.id)
        return render(request, 'orders/checkout.html')
    return render(request, 'orders/checkout.html', {'order': order})


def customize_order(request, order_id):
    user = _get_active_user(request)
    order = get_object_or_404(Order, id=order_id, user=user)
    if request.method == 'POST':
        form = CustomizationForm(request.POST)
        if form.is_valid():
            customization = form.save(commit=False)
            customization.order = order
            customization.save()
            return redirect('payment')
    else:
        form = CustomizationForm()

    return render(request, 'orders/customize_order.html', {'form': form, 'order': order})


def payment(request):
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method == 'cod':
            return redirect('order_confirm')

        elif payment_method == 'mpesa':
            mpesa_phone = request.POST.get('mpesa_phone')
            if mpesa_phone:
                return redirect('payment_success')
            return redirect('payment')

        elif payment_method == 'card':
            card_number = request.POST.get('card_number')
            expiry = request.POST.get('expiry')
            cvv = request.POST.get('cvv')

            if card_number and expiry and cvv:
                return redirect('payment_success')
            else:
                return redirect('payment')

    return render(request, 'orders/payment.html')


def payment_success(request):
    return render(request, 'orders/payment_success.html')


def order_confirm(request):
    return render(request, 'orders/order_confirm.html')

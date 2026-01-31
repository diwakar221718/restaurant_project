from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.db import transaction
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone

from core.models import MenuItem, Category, Table, Reservation, Order, OrderItem, Payment, Customer

# helper
def _get_or_create_customer(user):
    customer, _ = Customer.objects.get_or_create(user=user)
    return customer

# Public views
def home(request):
    latest = MenuItem.objects.filter(is_available=True)[:6]
    return render(request, 'core/home.html', {'latest_items': latest})

def menu_view(request):
    categories = Category.objects.all()
    items = MenuItem.objects.filter(is_available=True)
    return render(request, 'core/menu.html', {'categories': categories, 'items': items})

# Cart (session)
@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    cart = request.session.get('cart', {})
    cart[str(item_id)] = cart.get(str(item_id), 0) + 1
    request.session['cart'] = cart
    request.session.modified = True
    return redirect('menu')

@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(pk=int(sid))
        except MenuItem.DoesNotExist:
            continue
        subtotal = mi.price * qty
        items.append({'item': mi, 'qty': qty, 'subtotal': subtotal})
        total += subtotal
    return render(request, 'core/cart.html', {'items': items, 'total': total})

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(pk=int(sid))
        except MenuItem.DoesNotExist:
            continue
        subtotal = mi.price * qty
        items.append({'item': mi, 'qty': qty, 'subtotal': subtotal})
        total += subtotal
    return render(request, 'core/checkout.html', {'items': items, 'total': total})

# Place order and create Payment (PENDING)
@login_required
@transaction.atomic
def place_order(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('menu')

    customer = _get_or_create_customer(request.user)

    order = Order.objects.create(customer=customer, total_amount=0)
    total = 0
    for sid, qty in cart.items():
        try:
            mi = MenuItem.objects.get(pk=int(sid))
        except MenuItem.DoesNotExist:
            continue
        qty = int(qty)
        OrderItem.objects.create(order=order, item=mi, quantity=qty, unit_price=mi.price)
        total += mi.price * qty

    order.total_amount = total
    order.save()

    Payment.objects.create(order=order, amount=total, status='PENDING')

    # clear cart
    request.session['cart'] = {}
    request.session.modified = True

    return redirect('order_success')

def order_success(request):
    return render(request, 'core/order_success.html')

# My orders
@login_required
def my_orders(request):
    customer = Customer.objects.filter(user=request.user).first()
    orders = Order.objects.filter(customer=customer).order_by('-ordered_at') if customer else []
    return render(request, 'core/orders.html', {'orders': orders})

# Reservation
@login_required
@transaction.atomic
def reservation_view(request):
    customer = _get_or_create_customer(request.user)
    if request.method == 'POST':
        date = request.POST.get('date')
        time_str = request.POST.get('time')
        persons = int(request.POST.get('persons', 1))

        suitable = Table.objects.filter(seats__gte=persons).order_by('seats')
        chosen = None
        for t in suitable:
            conflict = Reservation.objects.filter(table=t, date=date, time=time_str).exists()
            if not conflict:
                chosen = t
                break
        if not chosen:
            return render(request, 'core/reservation.html', {'error': 'No available table for that date/time.'})
        Reservation.objects.create(customer=customer, table=chosen, date=date, time=time_str)
        return redirect('reservation_success')
    return render(request, 'core/reservation.html')

def reservation_success(request):
    return render(request, 'core/reservation_success.html')

# Dashboard (in core)
@login_required
def dashboard(request):
    customer = Customer.objects.filter(user=request.user).first()
    recent_orders = Order.objects.filter(customer=customer).order_by('-ordered_at')[:5] if customer else []
    return render(request, 'core/dashboard.html', {'customer': customer, 'recent_orders': recent_orders})

# Staff helpers
def is_staff(user): return user.is_staff

@user_passes_test(is_staff)
def staff_dashboard(request):
    status = request.GET.get('status', '')
    if status:
        orders = Order.objects.filter(status=status).order_by('-ordered_at')
    else:
        orders = Order.objects.all().order_by('-ordered_at')[:50]
    return render(request, 'core/staff_dashboard.html', {'orders': orders, 'status': status})

@user_passes_test(is_staff)
def staff_update_order(request):
    if request.method != 'POST':
        return HttpResponseForbidden()
    order_id = request.POST.get('order_id')
    action = request.POST.get('action')
    order = get_object_or_404(Order, pk=order_id)
    if action == 'status':
        new_status = request.POST.get('new_status')
        valid = [k for k,v in Order.STATUS_CHOICES]
        if new_status in valid:
            order.status = new_status
            order.save()
    elif action == 'mark_paid':
        payment = getattr(order, 'payment', None)
        if not payment:
            Payment.objects.create(order=order, amount=order.total_amount, status='PAID', paid_at=timezone.now())
        else:
            payment.status = 'PAID'
            payment.paid_at = timezone.now()
            payment.amount = order.total_amount
            payment.save()
    return redirect('staff_dashboard')

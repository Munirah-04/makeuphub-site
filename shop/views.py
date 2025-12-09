from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from .forms import LoginForm, RegisterForm, AddToBasketForm, UpdateBasketForm
from .models import Product, Order, OrderItem

BASKET_SESSION_KEY = "basket"


def _get_basket(request):
    return request.session.get(BASKET_SESSION_KEY, {})


def _save_basket(request, basket):
    request.session[BASKET_SESSION_KEY] = basket
    request.session.modified = True


def index(request):
    products = Product.objects.all().order_by('id')
    return render(request, 'shop/index.html', {"products": products})


def product_view(request, id):
    product = Product.objects.filter(id=id).first()
    if product is None:
        return redirect('shop:index')

    if request.method == 'POST':
        form = AddToBasketForm(request.POST)
        if form.is_valid():
            qty = form.cleaned_data['quantity']
            basket = _get_basket(request)
            key = str(product.id)
            basket[key] = basket.get(key, 0) + qty
            _save_basket(request, basket)
            messages.success(request, f"Added {qty} × {product.name} to basket.")
            return redirect('shop:basket')
    else:
        form = AddToBasketForm()

    return render(request, 'shop/product.html', {"product": product, "form": form})


def basket_view(request):
    basket = _get_basket(request)
    items = []
    total = 0.0

    for pid_str, qty in basket.items():
        product = Product.objects.filter(id=int(pid_str)).first()
        if product is None:
            continue

        subtotal = float(product.price) * qty
        items.append({
            "product": product,
            "quantity": qty,
            "subtotal": subtotal,
            "form": UpdateBasketForm(initial={"product_id": product.id, "quantity": qty}),
        })
        total += subtotal

    if request.method == 'POST':
        form = UpdateBasketForm(request.POST)
        if form.is_valid():
            product_id = str(form.cleaned_data['product_id'])
            quantity = form.cleaned_data['quantity']

            if quantity <= 0:
                basket.pop(product_id, None)
                messages.info(request, "Item removed from basket.")
            else:
                basket[product_id] = quantity
                messages.success(request, "Basket updated.")

            _save_basket(request, basket)
            return redirect('shop:basket')

    return render(request, 'shop/basket.html', {"items": items, "total": total})


def order_view(request):
    basket = _get_basket(request)
    if not basket:
        messages.warning(request, "Your basket is empty.")
        return redirect('shop:index')

    items = []
    total = 0.0

    for pid_str, qty in basket.items():
        product = Product.objects.filter(id=int(pid_str)).first()
        if product is None:
            continue

        subtotal = float(product.price) * qty
        items.append({
            "product": product,
            "quantity": qty,
            "subtotal": subtotal
        })
        total += subtotal

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "Please login to place an order.")
            return redirect('shop:login')

        order = Order.objects.create(user=request.user)

        for it in items:
            OrderItem.objects.create(
                order=order,
                product=it['product'],
                quantity=it['quantity'],
                price_at_purchase=it['product'].price,
            )

        _save_basket(request, {})
        messages.success(request, f"Order #{order.id} placed successfully!")
        return redirect('shop:index')

    return render(request, 'shop/order.html', {"items": items, "total": total})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )

            if user is not None:
                login(request, user)
                messages.success(request, "Logged in successfully.")
                return HttpResponseRedirect(reverse('shop:index'))

            messages.error(request, "Invalid username or password.")

    else:
        form = LoginForm()

    return render(request, 'shop/login.html', {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "Logged out.")
    return redirect('shop:index')


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                User.objects.create_user(username=username, password=password)
                messages.success(request, "Account created. Please login.")
                return redirect('shop:login')

    else:
        form = RegisterForm()

    return render(request, 'shop/register.html', {"form": form})

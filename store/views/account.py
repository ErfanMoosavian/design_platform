from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from store.forms import CustomerRegisterForm
from store.models import Order, Product
from store.services.access import get_active_subscription, get_user_purchased_products
from store.services.payment import start_payment_for_order
from store.services.wallet import get_or_create_wallet


def account_login(request):
    if request.user.is_authenticated:
        return redirect("account_dashboard")

    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        identifier = request.POST.get("identifier", "").strip()
        password = request.POST.get("password", "")

        username_to_auth = identifier
        if "@" in identifier:
            matched = User.objects.filter(email__iexact=identifier).first()
            if matched:
                username_to_auth = matched.username

        user = authenticate(request, username=username_to_auth, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"خوش آمدی {user.username}!")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("account_dashboard")

        messages.error(request, "نام کاربری/ایمیل یا رمز عبور اشتباه است.")

    return render(request, "store/account/login.html", {"active_page": "account", "next_url": next_url})


def account_register(request):
    if request.user.is_authenticated:
        return redirect("account_dashboard")

    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        form = CustomerRegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password1"],
            )
            get_or_create_wallet(user)
            login(request, user)
            messages.success(request, "حساب کاربری شما با موفقیت ساخته شد!")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("account_dashboard")
    else:
        form = CustomerRegisterForm()

    return render(request, "store/account/register.html", {"active_page": "account", "form": form, "next_url": next_url})


def account_logout(request):
    logout(request)
    messages.success(request, "با موفقیت از حساب کاربری خارج شدید.")
    return redirect("home")


@login_required(login_url="account_login")
def account_dashboard(request):
    purchased_products = get_user_purchased_products(request.user)
    active_sub = get_active_subscription(request.user)
    wallet = get_or_create_wallet(request.user)
    wallet_transactions = wallet.transactions.all()[:25] if wallet else []
    wishlist_products = Product.objects.filter(
        wishlisted_by__user=request.user,
        is_active=True,
    ).select_related("category")
    vip_products = (
        Product.objects.filter(is_active=True, is_vip_included=True).select_related("category")
        if active_sub
        else Product.objects.none()
    )
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items__product", "items__membership_plan")
    )

    context = {
        "active_page": "account",
        "purchased_products": purchased_products,
        "wishlist_products": wishlist_products,
        "active_sub": active_sub,
        "vip_products": vip_products,
        "orders": orders,
        "wallet": wallet,
        "wallet_transactions": wallet_transactions,
    }
    return render(request, "store/account/dashboard.html", context)


@login_required(login_url="account_login")
@require_POST
def wallet_topup_start(request):
    raw_amount = request.POST.get("amount", "").replace(",", "").strip()
    gateway_choice = request.POST.get("gateway", "zarinpal")

    try:
        amount = int(raw_amount)
    except ValueError:
        messages.error(request, "لطفاً مبلغ شارژ را به عدد معتبر وارد کنید.")
        return redirect("account_dashboard")

    if amount < 50_000 or amount > 50_000_000:
        messages.error(request, "مبلغ شارژ کیف پول باید بین ۵۰ هزار تا ۵۰ میلیون تومان باشد.")
        return redirect("account_dashboard")

    order = Order.objects.create(
        user=request.user,
        subtotal_amount=amount,
        discount_amount=0,
        total_amount=amount,
        wallet_topup_amount=amount,
        status="pending",
    )
    return start_payment_for_order(request, order, gateway_choice=gateway_choice)
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from store.models import MembershipPlan, Order, UserSubscription
from store.services.access import get_active_subscription, get_user_purchased_products
from store.services.cart import clear_cart
from store.services.test_account import (
    IMPERSONATOR_SESSION_KEY,
    get_or_create_test_customer,
    get_test_customer_config,
)
from store.views.studio import staff_required


@staff_required
def studio_test_customer(request):
    test_user, _ = get_or_create_test_customer()
    active_sub = get_active_subscription(test_user)
    purchased_count = get_user_purchased_products(test_user).count()
    orders_count = Order.objects.filter(user=test_user).count()

    context = {
        "active_nav": "test_customer",
        "test_user": test_user,
        "active_sub": active_sub,
        "purchased_count": purchased_count,
        "orders_count": orders_count,
        "default_password_hint": get_test_customer_config()["default_password"],
    }
    return render(request, "studio/test_customer.html", context)


@staff_required
@require_POST
def studio_impersonate_test_customer(request):
    """ورود یک‌کلیکی مدیر به حساب تست مشتری با امکان بازگشت امن"""
    test_user, _ = get_or_create_test_customer()
    admin_id = request.user.pk
    login(request, test_user, backend="django.contrib.auth.backends.ModelBackend")
    request.session[IMPERSONATOR_SESSION_KEY] = admin_id
    request.session.modified = True
    messages.success(request, f"وارد حالت تست مشتری ({test_user.username}) شدید. هر زمان خواستید از نوار بالا به استودیو برگردید.")
    return redirect("account_dashboard")


@require_POST
def studio_return_admin(request):
    """بازگشت امن یک‌کلیکی از حالت تست مشتری به پنل مدیریت"""
    admin_id = request.session.pop(IMPERSONATOR_SESSION_KEY, None)
    if not admin_id:
        return redirect("home")

    admin_user = User.objects.filter(pk=admin_id, is_active=True, is_staff=True).first()
    if not admin_user:
        return redirect("studio_login")

    login(request, admin_user, backend="django.contrib.auth.backends.ModelBackend")
    messages.success(request, "با موفقیت به حساب مدیریت استودیو برگشتید.")
    return redirect("studio_test_customer")


@staff_required
@require_POST
def studio_test_customer_password(request):
    test_user, _ = get_or_create_test_customer()
    new_password = request.POST.get("new_password", "").strip()
    if len(new_password) < 8:
        messages.error(request, "برای امنیت سایت آنلاین، رمز عبور حساب تست باید حداقل ۸ کاراکتر باشد.")
        return redirect("studio_test_customer")

    test_user.set_password(new_password)
    test_user.save()
    messages.success(request, "رمز عبور حساب تست مشتری با موفقیت تغییر کرد.")
    return redirect("studio_test_customer")


@staff_required
@require_POST
def studio_test_customer_toggle_vip(request):
    test_user, _ = get_or_create_test_customer()
    active_sub = get_active_subscription(test_user)
    if active_sub:
        UserSubscription.objects.filter(user=test_user).delete()
        messages.success(request, "اشتراک VIP حساب تست غیرفعال شد (اکنون مثل کاربر عادی است).")
    else:
        plan = MembershipPlan.objects.filter(is_active=True).first()
        now = timezone.now()
        UserSubscription.objects.create(
            user=test_user,
            plan=plan,
            start_date=now,
            end_date=now + timedelta(days=30),
            is_active=True,
        )
        messages.success(request, "اشتراک VIP سی‌روزه برای حساب تست فعال شد.")
    return redirect("studio_test_customer")


@staff_required
@require_POST
def studio_test_customer_reset(request):
    test_user, _ = get_or_create_test_customer()
    deleted_orders, _ = Order.objects.filter(user=test_user).delete()
    UserSubscription.objects.filter(user=test_user).delete()
    clear_cart(request)
    messages.success(request, f"سفارش‌ها و اشتراک حساب تست پاکسازی شد (تعداد رکورد پاک‌شده: {deleted_orders}). آماده تست مجدد از صفر!")
    return redirect("studio_test_customer")
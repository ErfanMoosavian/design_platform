import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from store.models import MembershipPlan, Order, OrderItem, Product
from store.services.access import user_can_download_product
from store.services.cart import (
    add_plan_to_cart,
    add_product_to_cart,
    apply_coupon_to_cart,
    clear_cart,
    get_cart_summary,
    remove_coupon_from_cart,
    remove_from_cart,
)
from store.services.payment import (
    get_payment_mode,
    is_az_gateway_ready,
    start_payment_for_order,
    verify_order_payment,
)
from store.services.wallet import get_wallet_balance, pay_order_with_wallet


def _render_cart_htmx(request, toast_msg):
    return render(
        request,
        "store/partials/cart_htmx_response.html",
        {"cart_summary": get_cart_summary(request), "toast_message": toast_msg},
    )


@require_POST
def cart_add_product(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    added = add_product_to_cart(request, product)
    msg = f"«{product.title}» به سبد خرید اضافه شد" if added else "این محصول همین حالا در سبد خرید شما هست"
    if request.headers.get("HX-Request") == "true":
        return _render_cart_htmx(request, msg)
    messages.success(request, msg)
    return redirect("product_detail", slug=product.slug)


@require_POST
def cart_add_plan(request, pk):
    plan = get_object_or_404(MembershipPlan, pk=pk, is_active=True)
    add_plan_to_cart(request, plan)
    msg = f"اشتراک «{plan.name}» در سبد خرید قرار گرفت"
    if request.headers.get("HX-Request") == "true":
        return _render_cart_htmx(request, msg)
    messages.success(request, msg)
    return redirect("checkout_view")


@require_POST
def cart_remove_item(request, kind, pk):
    remove_from_cart(request, kind, pk)
    msg = "آیتم از سبد خرید حذف شد"
    if request.headers.get("HX-Request") == "true":
        return _render_cart_htmx(request, msg)
    return redirect("checkout_view")


@require_POST
def cart_apply_coupon(request):
    code = request.POST.get("coupon_code", "")
    ok, msg = apply_coupon_to_cart(request, code)
    if ok:
        messages.success(request, msg)
    else:
        messages.error(request, msg)
    return redirect("checkout_view")


@require_POST
def cart_remove_coupon(request):
    remove_coupon_from_cart(request)
    messages.info(request, "کد تخفیف از سبد خرید حذف شد.")
    return redirect("checkout_view")


@login_required(login_url="account_login")
def checkout_view(request):
    cart = get_cart_summary(request)
    if cart["count"] == 0:
        messages.info(request, "سبد خرید شما خالی است؛ ابتدا یک محصول یا اشتراک انتخاب کنید.")
        return redirect("catalog")

    wallet_balance = get_wallet_balance(request.user)
    can_pay_with_wallet = cart["total_amount"] > 0 and wallet_balance >= cart["total_amount"]

    return render(
        request,
        "store/checkout/checkout.html",
        {
            "active_page": "checkout",
            "cart": cart,
            "wallet_balance": wallet_balance,
            "can_pay_with_wallet": can_pay_with_wallet,
            "payment_mode": get_payment_mode(),
            "az_ready": is_az_gateway_ready(),
        },
    )


@login_required(login_url="account_login")
@require_POST
def checkout_start_payment(request):
    cart = get_cart_summary(request)
    if cart["count"] == 0:
        messages.error(request, "سبد خرید شما خالی است.")
        return redirect("catalog")

    gateway_choice = request.POST.get("gateway", "zarinpal")

    order = Order.objects.create(
        user=request.user,
        subtotal_amount=cart["subtotal_amount"],
        discount_amount=cart["discount_amount"],
        coupon=cart["coupon_obj"],
        total_amount=cart["total_amount"],
        status="pending",
    )

    for item in cart["items"]:
        if item["kind"] == "product":
            OrderItem.objects.create(
                order=order,
                product=item["object"],
                item_title=item["title"],
                price_at_purchase=item["price"],
            )
        else:
            OrderItem.objects.create(
                order=order,
                membership_plan=item["object"],
                item_title=item["title"],
                price_at_purchase=item["price"],
            )

    if order.total_amount == 0:
        clear_cart(request)
        return start_payment_for_order(request, order, gateway_choice="free")

    if gateway_choice == "wallet":
        ok, msg = pay_order_with_wallet(request.user, order.pk)
        if ok:
            clear_cart(request)
            messages.success(request, msg)
            return redirect("checkout_receipt", order_code=order.order_code)
        order.status = "failed"
        order.save(update_fields=["status"])
        messages.error(request, msg)
        return redirect("checkout_view")

    return start_payment_for_order(request, order, gateway_choice=gateway_choice)


@login_required(login_url="account_login")
def checkout_sandbox(request, order_code):
    order = get_object_or_404(Order, order_code=order_code, user=request.user)
    if order.status == "paid":
        return redirect("checkout_receipt", order_code=order.order_code)
    return render(request, "store/checkout/sandbox_gateway.html", {"order": order})


def checkout_callback(request, order_code):
    order = get_object_or_404(Order, order_code=order_code)
    success, msg = verify_order_payment(request, order)

    if success:
        if order.wallet_topup_amount == 0:
            clear_cart(request)
        messages.success(request, msg)
    else:
        messages.error(request, msg)

    if request.user.is_authenticated and request.user.pk == order.user_id:
        return redirect("checkout_receipt", order_code=order.order_code)
    return redirect("account_login")


@login_required(login_url="account_login")
def checkout_receipt(request, order_code):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product", "items__membership_plan"),
        order_code=order_code,
        user=request.user,
    )
    return render(request, "store/checkout/receipt.html", {"active_page": "account", "order": order})


@login_required(login_url="account_login")
def secure_download_product(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)

    if not user_can_download_product(request.user, product):
        messages.error(request, "برای دانلود این فایل ابتدا باید آن را خریداری کنید یا اشتراک VIP فعال داشته باشید.")
        return redirect("product_detail", slug=product.slug)

    if not product.downloadable_file or not product.downloadable_file.storage.exists(product.downloadable_file.name):
        messages.error(request, "فایل دانلودی برای این محصول هنوز آپلود نشده است.")
        return redirect("product_detail", slug=product.slug)

    Product.objects.filter(pk=product.pk).update(downloads_count=F("downloads_count") + 1)

    filename = os.path.basename(product.downloadable_file.name)
    file_handle = product.downloadable_file.open("rb")
    return FileResponse(file_handle, as_attachment=True, filename=filename)
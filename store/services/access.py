from datetime import timedelta
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from store.models import Coupon, Order, OrderItem, Product, UserSubscription

CASHBACK_PERCENT = 5


def get_active_subscription(user):
    if not user or not user.is_authenticated:
        return None
    now = timezone.now()
    return (
        UserSubscription.objects.filter(user=user, is_active=True, end_date__gt=now)
        .select_related("plan")
        .order_by("-end_date")
        .first()
    )


def user_has_active_vip(user):
    return get_active_subscription(user) is not None


def user_has_purchased_product(user, product):
    if not user or not user.is_authenticated:
        return False
    return OrderItem.objects.filter(order__user=user, order__status="paid", product=product).exists()


def user_can_download_product(user, product):
    if not user or not user.is_authenticated:
        return False
    if user.is_staff:
        return True
    if product.is_free:
        return True
    if user_has_purchased_product(user, product):
        return True
    if product.is_vip_included and user_has_active_vip(user):
        return True
    return False


def get_user_purchased_products(user):
    if not user or not user.is_authenticated:
        return Product.objects.none()
    purchased_ids = (
        OrderItem.objects.filter(order__user=user, order__status="paid", product__isnull=False)
        .values_list("product_id", flat=True)
        .distinct()
    )
    return Product.objects.filter(pk__in=purchased_ids, is_active=True).select_related("category")


def fulfill_paid_order(order_pk, ref_id=""):
    """
    تحویل اتمیک و ضدتکرار سفارش:
    - شارژ آنلاین کیف پول (اگر سفارش از نوع شارژ باشد)
    - فعال‌سازی اشتراک VIP
    - ثبت مصرف کد تخفیف
    - واریز ۵٪ هدیه کش‌بک به کیف پول خریدار
    """
    from store.services.wallet import credit_wallet

    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order_pk)
        if order.is_fulfilled and order.status == "paid":
            return order

        order.status = "paid"
        if ref_id:
            order.ref_id = ref_id
        order.paid_at = order.paid_at or timezone.now()

        # ۱. اگر این سفارش، شارژ آنلاین کیف پول باشد
        if order.wallet_topup_amount > 0:
            credit_wallet(
                order.user,
                order.wallet_topup_amount,
                description=f"شارژ آنلاین کیف پول (سفارش {order.order_code})",
                tx_type="deposit",
                reference=f"TOPUP-{order.order_code}",
            )
        else:
            # ۲. فعال‌سازی اشتراک ویژه در صورت وجود در سفارش
            now = timezone.now()
            for item in order.items.select_related("membership_plan").all():
                plan = item.membership_plan
                if not plan:
                    continue
                current_sub = (
                    UserSubscription.objects.filter(user=order.user, is_active=True, end_date__gt=now)
                    .order_by("-end_date")
                    .first()
                )
                if current_sub:
                    current_sub.end_date = current_sub.end_date + timedelta(days=plan.duration_days)
                    current_sub.plan = plan
                    current_sub.save(update_fields=["end_date", "plan"])
                else:
                    UserSubscription.objects.create(
                        user=order.user,
                        plan=plan,
                        start_date=now,
                        end_date=now + timedelta(days=plan.duration_days),
                        is_active=True,
                    )

            # ۳. افزایش شمارنده استفاده کد تخفیف
            if order.coupon_id:
                Coupon.objects.filter(pk=order.coupon_id).update(used_count=F("used_count") + 1)

            # ۴. واریز ۵٪ هدیه کش‌بک به کیف پول برای خریدهای پولی
            if order.total_amount > 0 and order.gateway_name != "free":
                cashback = int(round(order.total_amount * CASHBACK_PERCENT / 100))
                if cashback > 0:
                    credit_wallet(
                        order.user,
                        cashback,
                        description=f"هدیه ۵٪ کش‌بک سفارش {order.order_code}",
                        tx_type="bonus",
                        reference=f"CB-{order.order_code}",
                    )
                    order.cashback_awarded = cashback

        order.is_fulfilled = True
        order.save(update_fields=["status", "ref_id", "paid_at", "cashback_awarded", "is_fulfilled"])
        return order
from django.utils import timezone
from store.models import Coupon

COUPON_SESSION_KEY = "dp_applied_coupon_code"


def get_session_coupon_code(request):
    return (request.session.get(COUPON_SESSION_KEY) or "").strip().upper()


def set_session_coupon_code(request, code):
    request.session[COUPON_SESSION_KEY] = code.strip().upper()
    request.session.modified = True


def clear_session_coupon(request):
    if COUPON_SESSION_KEY in request.session:
        del request.session[COUPON_SESSION_KEY]
        request.session.modified = True


def validate_coupon_for_amount(code, subtotal):
    """
    بررسی دقیق اعتبار کد تخفیف و محاسبه مبلغ دقیق تخفیف به تومان.
    خروجی: (coupon_or_None, discount_amount, error_message)
    """
    clean_code = (code or "").strip().upper()
    if not clean_code:
        return None, 0, "لطفاً کد تخفیف را وارد کنید."

    coupon = Coupon.objects.filter(code__iexact=clean_code).first()
    if not coupon or not coupon.is_active:
        return None, 0, "کد تخفیف واردشده معتبر نیست یا غیرفعال شده است."

    if coupon.valid_until and coupon.valid_until < timezone.now():
        return None, 0, "مهلت استفاده از این کد تخفیف به پایان رسیده است."

    if coupon.max_uses > 0 and coupon.used_count >= coupon.max_uses:
        return None, 0, "ظرفیت استفاده از این کد تخفیف تکمیل شده است."

    if subtotal <= 0:
        return None, 0, "این سفارش رایگان است و نیازی به کد تخفیف ندارد."

    if subtotal < coupon.min_order_amount:
        return None, 0, f"حداقل مبلغ سبد برای این کد تخفیف {coupon.min_order_amount:,} تومان است."

    if coupon.discount_type == "percent":
        discount = int(round((subtotal * min(coupon.value, 100)) / 100))
        if coupon.max_discount and discount > coupon.max_discount:
            discount = coupon.max_discount
    else:
        discount = min(coupon.value, subtotal)

    discount = max(0, min(discount, subtotal))
    return coupon, discount, ""
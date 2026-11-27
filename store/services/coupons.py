from django.utils import timezone
from store.models import Coupon


def validate_coupon(code, subtotal_amount):
    """
    بررسی کامل اعتبار کد تخفیف و محاسبه دقیق مبلغ تخفیف.
    خروجی: (coupon_obj, discount_amount, error_message)
    """
    cleaned = (code or "").strip().upper()
    if not cleaned:
        return None, 0, "لطفاً کد تخفیف را وارد کنید."

    coupon = Coupon.objects.filter(code=cleaned, is_active=True).first()
    if not coupon:
        return None, 0, "کد تخفیف واردشده معتبر نیست یا غیرفعال شده است."

    if coupon.expires_at and coupon.expires_at <= timezone.now():
        return None, 0, "مهلت استفاده از این کد تخفیف به پایان رسیده است."

    if coupon.max_uses > 0 and coupon.used_count >= coupon.max_uses:
        return None, 0, "سقف مجاز استفاده از این کد تخفیف تکمیل شده است."

    if subtotal_amount < coupon.min_order_amount:
        return None, 0, f"حداقل مبلغ سبد خرید برای این کد {coupon.min_order_amount:,} تومان است."

    if subtotal_amount <= 0:
        return None, 0, "سبد خرید شما رایگان است و نیازی به کد تخفیف ندارد."

    if coupon.discount_type == "percent":
        pct = min(max(coupon.value, 0), 100)
        discount = int(round(subtotal_amount * pct / 100))
    else:
        discount = min(coupon.value, subtotal_amount)

    return coupon, discount, ""
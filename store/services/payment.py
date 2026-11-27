import uuid
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse
from store.services.access import fulfill_paid_order


def get_payment_mode():
    return getattr(settings, "PAYMENT_MODE", "sandbox")


def is_az_gateway_ready():
    return bool(getattr(settings, "AZ_GATEWAYS_ENABLED", False))


def start_payment_for_order(request, order, gateway_choice="zarinpal"):
    if order.total_amount <= 0:
        order.gateway_name = "free"
        order.tracking_code = f"FREE-{uuid.uuid4().hex[:8].upper()}"
        order.save(update_fields=["gateway_name", "tracking_code"])
        fulfill_paid_order(order.pk, ref_id=order.tracking_code)
        return redirect("checkout_receipt", order_code=order.order_code)

    mode = get_payment_mode()

    if mode == "azbankgateways" and is_az_gateway_ready():
        from azbankgateways import bankfactories
        from azbankgateways.models import BankType

        factory = bankfactories.BankFactory()
        bank_type = BankType.ZIBAL if gateway_choice == "zibal" else BankType.ZARINPAL
        bank = factory.create(bank_type)
        bank.set_request(request)
        bank.set_amount(order.total_amount)
        bank.set_client_callback_url(reverse("checkout_callback", args=[order.order_code]))
        bank_record = bank.ready()

        order.gateway_name = gateway_choice
        order.tracking_code = str(bank_record.tracking_code)
        order.save(update_fields=["gateway_name", "tracking_code"])
        return bank.redirect_gateway()

    order.gateway_name = "sandbox"
    order.tracking_code = f"SBX-{uuid.uuid4().hex[:10].upper()}"
    order.save(update_fields=["gateway_name", "tracking_code"])
    return redirect("checkout_sandbox", order_code=order.order_code)


def verify_order_payment(request, order):
    if order.is_fulfilled and order.status == "paid":
        return True, "این سفارش پیش‌تر تایید شده است."

    if order.gateway_name == "sandbox":
        result = request.GET.get("result", "")
        if result == "success":
            ref_id = f"REF-{uuid.uuid4().hex[:8].upper()}"
            fulfill_paid_order(order.pk, ref_id=ref_id)
            if order.wallet_topup_amount > 0:
                return True, f"کیف پول شما به مبلغ {order.wallet_topup_amount:,} تومان با موفقیت شارژ شد."
            return True, "پرداخت با موفقیت تایید شد و دسترسی فایل‌ها باز شد."
        order.status = "canceled"
        order.save(update_fields=["status"])
        return False, "تراکنش لغو شد."

    if is_az_gateway_ready():
        from azbankgateways import default_settings as bank_settings, models as bank_models

        tc = request.GET.get(bank_settings.TRACKING_CODE_QUERY_PARAM) or order.tracking_code
        if not tc:
            order.status = "failed"
            order.save(update_fields=["status"])
            return False, "کد پیگیری بانکی یافت نشد."

        try:
            bank_record = bank_models.Bank.objects.get(tracking_code=tc)
        except bank_models.Bank.DoesNotExist:
            order.status = "failed"
            order.save(update_fields=["status"])
            return False, "رکورد تراکنش بانکی معتبر نیست."

        if bank_record.is_success and int(bank_record.amount) == int(order.total_amount):
            ref_id = str(getattr(bank_record, "reference_number", "") or tc)
            fulfill_paid_order(order.pk, ref_id=ref_id)
            return True, "پرداخت بانکی با موفقیت تایید شد."

        order.status = "failed"
        order.save(update_fields=["status"])
        return False, "پرداخت توسط بانک تایید نشد."

    order.status = "failed"
    order.save(update_fields=["status"])
    return False, "پیکربندی درگاه پرداخت فعال نیست."
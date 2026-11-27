from django.db import transaction
from store.models import Order, Wallet, WalletTransaction
from store.services.access import fulfill_paid_order


def get_or_create_wallet(user):
    if not user or not user.is_authenticated:
        return None
    wallet, _ = Wallet.objects.get_or_create(user=user)
    return wallet


def get_wallet_balance(user):
    wallet = get_or_create_wallet(user)
    return wallet.balance if wallet else 0


def credit_wallet(user, amount, description="شارژ کیف پول", tx_type="deposit", reference=""):
    amount = int(amount)
    if amount <= 0:
        raise ValueError("مبلغ شارژ باید بزرگ‌تر از صفر باشد.")

    with transaction.atomic():
        wallet, _ = Wallet.objects.select_for_update().get_or_create(user=user)
        if reference and WalletTransaction.objects.filter(wallet=wallet, reference=reference).exists():
            return wallet, False

        wallet.balance += amount
        wallet.save(update_fields=["balance", "updated_at"])
        WalletTransaction.objects.create(
            wallet=wallet,
            amount=amount,
            tx_type=tx_type,
            description=description,
            reference=reference,
        )
        return wallet, True


def pay_order_with_wallet(user, order_pk):
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order_pk, user=user)
        if order.is_fulfilled and order.status == "paid":
            return True, "این سفارش قبلاً پرداخت و تحویل شده است."

        wallet, _ = Wallet.objects.select_for_update().get_or_create(user=user)
        if wallet.balance < order.total_amount:
            return False, "موجودی کیف پول شما برای پرداخت این سفارش کافی نیست."

        wallet.balance -= order.total_amount
        wallet.save(update_fields=["balance", "updated_at"])

        WalletTransaction.objects.create(
            wallet=wallet,
            amount=order.total_amount,
            tx_type="purchase",
            description=f"پرداخت سفارش {order.order_code}",
            reference=order.order_code,
        )

        ref_id = f"WLT-{order.order_code}"
        order.gateway_name = "wallet"
        order.tracking_code = ref_id
        order.save(update_fields=["gateway_name", "tracking_code"])

        fulfill_paid_order(order.pk, ref_id=ref_id)
        return True, "پرداخت با موفقیت از کیف پول انجام شد و فایل‌های شما فعال شدند."
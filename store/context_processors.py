from django.conf import settings
from store.models import WishlistItem
from store.services.access import get_active_subscription
from store.services.cart import get_cart_summary
from store.services.test_account import IMPERSONATOR_SESSION_KEY
from store.services.wallet import get_wallet_balance


def global_store_context(request):
    active_sub = get_active_subscription(request.user)
    wishlist_ids = []
    if request.user.is_authenticated:
        wishlist_ids = list(
            WishlistItem.objects.filter(user=request.user).values_list("product_id", flat=True)
        )
    return {
        "cart_summary": get_cart_summary(request),
        "user_active_subscription": active_sub,
        "user_is_vip": active_sub is not None,
        "user_wallet_balance": get_wallet_balance(request.user),
        "user_wishlist_ids": wishlist_ids,
        "payment_mode": getattr(settings, "PAYMENT_MODE", "sandbox"),
        "is_impersonating_test_customer": bool(request.session.get(IMPERSONATOR_SESSION_KEY)),
    }
from django.urls import reverse
from store.models import MembershipPlan, Product
from store.services.coupons import validate_coupon

CART_SESSION_KEY = "dp_server_cart"
CART_COUPON_KEY = "dp_server_cart_coupon"
CASHBACK_PERCENT = 5


def _get_raw_cart(request):
    cart = request.session.get(CART_SESSION_KEY)
    if not isinstance(cart, dict):
        cart = {"products": [], "plans": []}
    cart.setdefault("products", [])
    cart.setdefault("plans", [])
    return cart


def _save_raw_cart(request, cart):
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True


def add_product_to_cart(request, product):
    cart = _get_raw_cart(request)
    if product.pk not in cart["products"]:
        cart["products"].append(product.pk)
        _save_raw_cart(request, cart)
        return True
    return False


def add_plan_to_cart(request, plan):
    cart = _get_raw_cart(request)
    already_same = cart["plans"] == [plan.pk]
    cart["plans"] = [plan.pk]
    _save_raw_cart(request, cart)
    return not already_same


def remove_from_cart(request, kind, item_id):
    cart = _get_raw_cart(request)
    key = "products" if kind == "product" else "plans"
    if item_id in cart[key]:
        cart[key].remove(item_id)
        _save_raw_cart(request, cart)
        return True
    return False


def apply_coupon_to_cart(request, code):
    summary = get_cart_summary(request)
    coupon, discount, error = validate_coupon(code, summary["subtotal_amount"])
    if error:
        return False, error
    request.session[CART_COUPON_KEY] = coupon.code
    request.session.modified = True
    return True, f"کد تخفیف {coupon.code} اعمال شد ({discount:,} تومان کاهش قیمت)."


def remove_coupon_from_cart(request):
    if CART_COUPON_KEY in request.session:
        del request.session[CART_COUPON_KEY]
        request.session.modified = True


def clear_cart(request):
    request.session[CART_SESSION_KEY] = {"products": [], "plans": []}
    request.session.pop(CART_COUPON_KEY, None)
    request.session.modified = True


def get_cart_summary(request):
    cart = _get_raw_cart(request)
    product_ids = cart["products"]
    plan_ids = cart["plans"]

    items = []
    subtotal_amount = 0

    products_map = {p.pk: p for p in Product.objects.filter(pk__in=product_ids, is_active=True)}
    valid_product_ids = []
    for pid in product_ids:
        product = products_map.get(pid)
        if not product:
            continue
        valid_product_ids.append(pid)
        price = product.final_price
        subtotal_amount += price
        items.append({
            "kind": "product",
            "id": product.pk,
            "title": product.title,
            "subtitle": product.get_product_type_display(),
            "price": price,
            "url": reverse("product_detail", args=[product.slug]),
            "cover_url": product.cover_image.url if product.cover_image else "",
            "object": product,
        })

    plans_map = {pl.pk: pl for pl in MembershipPlan.objects.filter(pk__in=plan_ids, is_active=True)}
    valid_plan_ids = []
    for pl_id in plan_ids:
        plan = plans_map.get(pl_id)
        if not plan:
            continue
        valid_plan_ids.append(pl_id)
        subtotal_amount += plan.price
        items.append({
            "kind": "plan",
            "id": plan.pk,
            "title": f"اشتراک ویژه: {plan.name}",
            "subtitle": f"اعتبار {plan.duration_days} روزه",
            "price": plan.price,
            "url": reverse("vip_plans"),
            "cover_url": "",
            "object": plan,
        })

    if valid_product_ids != product_ids or valid_plan_ids != plan_ids:
        _save_raw_cart(request, {"products": valid_product_ids, "plans": valid_plan_ids})

    coupon_code = request.session.get(CART_COUPON_KEY, "")
    coupon_obj = None
    discount_amount = 0
    if coupon_code and subtotal_amount > 0:
        coupon_obj, discount_amount, err = validate_coupon(coupon_code, subtotal_amount)
        if err:
            remove_coupon_from_cart(request)
            coupon_code = ""

    total_amount = max(subtotal_amount - discount_amount, 0)
    estimated_cashback = int(round(total_amount * CASHBACK_PERCENT / 100)) if total_amount > 0 else 0

    return {
        "items": items,
        "count": len(items),
        "subtotal_amount": subtotal_amount,
        "discount_amount": discount_amount,
        "coupon_code": coupon_obj.code if coupon_obj else "",
        "coupon_obj": coupon_obj,
        "total_amount": total_amount,
        "estimated_cashback": estimated_cashback,
    }
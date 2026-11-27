from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from store.forms import ProductReviewForm
from store.models import Article, Category, Course, MembershipPlan, Product, WishlistItem
from store.services.access import user_can_download_product, user_has_purchased_product


def _filter_products(request):
    query = request.GET.get("q", "").strip()
    cat_slug = request.GET.get("category", "").strip()
    ptype = request.GET.get("type", "").strip()
    pricing = request.GET.get("pricing", "").strip()

    products = Product.objects.filter(is_active=True).select_related("category")

    if query:
        products = products.filter(
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(software_compatibility__icontains=query)
            | Q(file_format__icontains=query)
        )
    if cat_slug:
        products = products.filter(category__slug=cat_slug)
    if ptype:
        products = products.filter(product_type=ptype)
    if pricing == "free":
        products = products.filter(is_free=True)
    elif pricing == "vip":
        products = products.filter(is_vip_included=True)

    return products, query, cat_slug, ptype, pricing


def home(request):
    products, query, cat_slug, ptype, pricing = _filter_products(request)

    if request.headers.get("HX-Request") == "true":
        return render(request, "store/partials/product_grid.html", {"products": products[:9], "query": query})

    context = {
        "active_page": "home",
        "categories": Category.objects.all(),
        "products": products[:9],
        "courses": Course.objects.filter(is_published=True)[:3],
        "articles": Article.objects.filter(is_published=True)[:3],
        "vip_plans": MembershipPlan.objects.filter(is_active=True)[:3],
        "stats": {
            "products": Product.objects.filter(is_active=True).count(),
            "categories": Category.objects.count(),
            "courses": Course.objects.filter(is_published=True).count(),
            "articles": Article.objects.filter(is_published=True).count(),
        },
        "query": query,
        "selected_category": cat_slug,
    }
    return render(request, "store/home.html", context)


def catalog(request):
    products, query, cat_slug, ptype, pricing = _filter_products(request)

    if request.headers.get("HX-Request") == "true":
        return render(request, "store/partials/product_grid.html", {"products": products, "query": query})

    context = {
        "active_page": "shop",
        "products": products,
        "categories": Category.objects.all(),
        "product_types": Product.PRODUCT_TYPE_CHOICES,
        "query": query,
        "selected_category": cat_slug,
        "selected_type": ptype,
        "selected_pricing": pricing,
    }
    return render(request, "store/catalog.html", context)


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug, is_active=True)
    related_products = Product.objects.filter(is_active=True).exclude(pk=product.pk).select_related("category")
    if product.category:
        same_cat = related_products.filter(category=product.category)[:3]
        related_products = same_cat if same_cat.exists() else related_products[:3]
    else:
        related_products = related_products[:3]

    reviews = product.reviews.filter(is_approved=True).select_related("user")
    rating_avg = reviews.aggregate(avg=Avg("rating"))["avg"]
    updates = product.updates.all()
    is_wishlisted = (
        request.user.is_authenticated
        and WishlistItem.objects.filter(user=request.user, product=product).exists()
    )

    context = {
        "active_page": "shop",
        "product": product,
        "related_products": related_products,
        "has_compare": bool(product.before_image and product.after_image),
        "has_video": bool(product.preview_video),
        "can_download": user_can_download_product(request.user, product),
        "has_purchased": user_has_purchased_product(request.user, product),
        "reviews": reviews,
        "reviews_count": reviews.count(),
        "rating_avg": round(rating_avg, 1) if rating_avg else None,
        "updates": updates,
        "review_form": ProductReviewForm(),
        "is_wishlisted": is_wishlisted,
    }
    return render(request, "store/product_detail.html", context)


@login_required(login_url="account_login")
@require_POST
def submit_product_review(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    form = ProductReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user = request.user
        review.rating = int(form.cleaned_data["rating"])
        review.is_verified_buyer = user_has_purchased_product(request.user, product)
        review.is_approved = True
        review.save()
        messages.success(request, "دیدگاه شما با موفقیت ثبت شد.")
    else:
        messages.error(request, "لطفاً متن دیدگاه خود را کامل وارد کنید.")
    return redirect(f"{reverse('product_detail', args=[product.slug])}#reviews")


@require_POST
def toggle_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    if not request.user.is_authenticated:
        login_url = f"{reverse('account_login')}?next={reverse('product_detail', args=[product.slug])}"
        if request.headers.get("HX-Request") == "true":
            resp = HttpResponse(status=204)
            resp["HX-Redirect"] = login_url
            return resp
        messages.info(request, "برای ذخیره در علاقه‌مندی‌ها ابتدا وارد حساب خود شوید.")
        return redirect(login_url)

    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if created:
        is_wishlisted = True
        toast_msg = f"«{product.title}» به علاقه‌مندی‌ها اضافه شد"
    else:
        item.delete()
        is_wishlisted = False
        toast_msg = "از لیست علاقه‌مندی‌ها حذف شد"

    if request.headers.get("HX-Request") == "true":
        return render(
            request,
            "store/partials/wishlist_btn.html",
            {
                "product": product,
                "is_wishlisted": is_wishlisted,
                "toast_message": toast_msg,
                "variant": request.POST.get("variant", "icon"),
            },
        )

    messages.success(request, toast_msg)
    return redirect(request.META.get("HTTP_REFERER") or reverse("product_detail", args=[product.slug]))


def courses_list(request):
    courses = Course.objects.filter(is_published=True).prefetch_related("lessons")
    return render(request, "store/courses_list.html", {"active_page": "courses", "courses": courses})


def articles_list(request):
    articles = Article.objects.filter(is_published=True).select_related("author")
    return render(request, "store/articles_list.html", {"active_page": "magazine", "articles": articles})


def article_detail(request, slug):
    article = get_object_or_404(Article.objects.select_related("author"), slug=slug, is_published=True)
    recent_articles = Article.objects.filter(is_published=True).exclude(pk=article.pk)[:3]
    return render(
        request,
        "store/article_detail.html",
        {"active_page": "magazine", "article": article, "recent_articles": recent_articles},
    )


def vip_plans(request):
    plans = MembershipPlan.objects.filter(is_active=True)
    vip_products_count = Product.objects.filter(is_active=True, is_vip_included=True).count()
    return render(
        request,
        "store/vip_plans.html",
        {"active_page": "vip", "plans": plans, "vip_products_count": vip_products_count},
    )
from functools import wraps
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from store.forms import (
    ArticleForm,
    CategoryForm,
    CouponForm,
    CourseForm,
    MembershipPlanForm,
    ProductForm,
    ProductUpdateForm,
)
from store.models import (
    Article,
    Category,
    Coupon,
    Course,
    MembershipPlan,
    Order,
    Product,
    ProductReview,
    UserSubscription,
)


def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return redirect("studio_login")
        return view_func(request, *args, **kwargs)
    return wrapper


def studio_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("studio_dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            messages.success(request, "خوش آمدید! وارد استودیو مدیریت شدید.")
            return redirect("studio_dashboard")
        messages.error(request, "نام کاربری یا رمز عبور اشتباه است.")

    return render(request, "studio/login.html")


def studio_logout(request):
    logout(request)
    messages.success(request, "با موفقیت از پنل مدیریت خارج شدید.")
    return redirect("studio_login")


@staff_required
def studio_dashboard(request):
    total_revenue = Order.objects.filter(status="paid").aggregate(total=Sum("total_amount"))["total"] or 0
    context = {
        "active_nav": "dashboard",
        "products_count": Product.objects.count(),
        "active_products_count": Product.objects.filter(is_active=True).count(),
        "categories_count": Category.objects.count(),
        "orders_count": Order.objects.count(),
        "paid_orders_count": Order.objects.filter(status="paid").count(),
        "articles_count": Article.objects.count(),
        "courses_count": Course.objects.count(),
        "vip_count": UserSubscription.objects.filter(is_active=True).count(),
        "total_revenue": total_revenue,
        "recent_products": Product.objects.select_related("category")[:6],
        "recent_orders": Order.objects.select_related("user")[:5],
    }
    return render(request, "studio/dashboard.html", context)


@staff_required
def studio_products(request):
    query = request.GET.get("q", "").strip()
    cat_id = request.GET.get("category", "").strip()
    products = Product.objects.select_related("category").all()

    if query:
        products = products.filter(
            Q(title__icontains=query) | Q(short_description__icontains=query) | Q(file_format__icontains=query)
        )
    if cat_id.isdigit():
        products = products.filter(category_id=int(cat_id))

    return render(
        request,
        "studio/products.html",
        {
            "active_nav": "products",
            "products": products,
            "categories": Category.objects.all(),
            "query": query,
            "selected_category": cat_id,
        },
    )


@staff_required
def studio_product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"محصول «{product.title}» با موفقیت ثبت شد.")
            return redirect("studio_products")
        messages.error(request, "لطفاً فیلدهای ستاره‌دار را بررسی کنید.")
    else:
        form = ProductForm()

    return render(request, "studio/product_form.html", {"active_nav": "products", "form": form, "is_edit": False})


@staff_required
def studio_product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"تغییرات «{product.title}» ذخیره شد.")
            return redirect("studio_products")
        messages.error(request, "لطفاً خطاهای فرم را بررسی کنید.")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "studio/product_form.html",
        {
            "active_nav": "products",
            "form": form,
            "product": product,
            "is_edit": True,
            "update_form": ProductUpdateForm(),
            "updates": product.updates.all(),
        },
    )


@staff_required
@require_POST
def studio_product_add_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductUpdateForm(request.POST)
    if form.is_valid():
        upd = form.save(commit=False)
        upd.product = product
        upd.save()
        messages.success(request, f"نسخه {upd.version} به تاریخچه آپدیت «{product.title}» اضافه شد.")
    else:
        messages.error(request, "لطفاً نسخه، عنوان و شرح تغییرات را کامل وارد کنید.")
    return redirect("studio_product_edit", pk=product.pk)


@staff_required
@require_POST
def studio_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    title = product.title
    product.delete()
    messages.success(request, f"محصول «{title}» حذف شد.")
    return redirect("studio_products")


@staff_required
@require_POST
def studio_product_toggle(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save(update_fields=["is_active"])
    state = "منتشر" if product.is_active else "مخفی"
    messages.success(request, f"وضعیت «{product.title}» به {state} تغییر کرد.")
    return redirect("studio_products")


@staff_required
def studio_categories(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save()
            messages.success(request, f"دسته‌بندی «{cat.name}» اضافه شد.")
            return redirect("studio_categories")
    else:
        form = CategoryForm()

    return render(
        request,
        "studio/categories.html",
        {"active_nav": "categories", "categories": Category.objects.all(), "form": form},
    )


@staff_required
@require_POST
def studio_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    name = category.name
    category.delete()
    messages.success(request, f"دسته‌بندی «{name}» حذف شد.")
    return redirect("studio_categories")


@staff_required
def studio_orders(request):
    orders = Order.objects.select_related("user").prefetch_related("items__product").all()
    return render(request, "studio/orders.html", {"active_nav": "orders", "orders": orders})


@staff_required
def studio_coupons(request):
    if request.method == "POST":
        form = CouponForm(request.POST)
        if form.is_valid():
            coupon = form.save()
            messages.success(request, f"کد تخفیف «{coupon.code}» ساخته شد.")
            return redirect("studio_coupons")
        messages.error(request, "کد تکراری است یا مقادیر معتبر نیستند.")
    else:
        form = CouponForm()

    return render(
        request,
        "studio/coupons.html",
        {"active_nav": "coupons", "form": form, "coupons": Coupon.objects.all()},
    )


@staff_required
@require_POST
def studio_coupon_toggle(request, pk):
    coupon = get_object_or_404(Coupon, pk=pk)
    coupon.is_active = not coupon.is_active
    coupon.save(update_fields=["is_active"])
    messages.success(request, f"وضعیت کد «{coupon.code}» تغییر کرد.")
    return redirect("studio_coupons")


@staff_required
@require_POST
def studio_coupon_delete(request, pk):
    coupon = get_object_or_404(Coupon, pk=pk)
    code = coupon.code
    coupon.delete()
    messages.success(request, f"کد تخفیف «{code}» حذف شد.")
    return redirect("studio_coupons")


@staff_required
def studio_reviews(request):
    reviews = ProductReview.objects.select_related("product", "user").all()
    return render(request, "studio/reviews.html", {"active_nav": "reviews", "reviews": reviews})


@staff_required
@require_POST
def studio_review_reply(request, pk):
    review = get_object_or_404(ProductReview, pk=pk)
    review.admin_reply = request.POST.get("admin_reply", "").strip()
    review.is_approved = True
    review.save(update_fields=["admin_reply", "is_approved"])
    messages.success(request, "پاسخ استودیو با موفقیت ثبت شد.")
    return redirect("studio_reviews")


@staff_required
@require_POST
def studio_review_delete(request, pk):
    review = get_object_or_404(ProductReview, pk=pk)
    review.delete()
    messages.success(request, "دیدگاه حذف شد.")
    return redirect("studio_reviews")


@staff_required
def studio_articles(request):
    if request.method == "POST":
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, f"مقاله «{article.title}» منتشر شد.")
            return redirect("studio_articles")
    else:
        form = ArticleForm()

    return render(
        request,
        "studio/content_hub.html",
        {
            "active_nav": "articles",
            "section_title": "مدیریت مقالات و مجله گرافیکی",
            "section_subtitle": "آموزش‌ها و مقالات سئوشده برای جذب مخاطب و رشد برند",
            "section_icon": "newspaper",
            "hub_type": "articles",
            "form": form,
            "items": Article.objects.all(),
        },
    )


@staff_required
def studio_courses(request):
    if request.method == "POST":
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save()
            messages.success(request, f"دوره «{course.title}» ثبت شد.")
            return redirect("studio_courses")
    else:
        form = CourseForm()

    return render(
        request,
        "studio/content_hub.html",
        {
            "active_nav": "courses",
            "section_title": "آکادمی و دوره‌های آموزشی",
            "section_subtitle": "تعریف دوره‌های ویدیویی و مدیریت شهریه و دسترسی‌ها",
            "section_icon": "graduation-cap",
            "hub_type": "courses",
            "form": form,
            "items": Course.objects.all(),
        },
    )


@staff_required
def studio_vip(request):
    if request.method == "POST":
        form = MembershipPlanForm(request.POST)
        if form.is_valid():
            plan = form.save()
            messages.success(request, f"پلن اشتراک «{plan.name}» ساخته شد.")
            return redirect("studio_vip")
    else:
        form = MembershipPlanForm()

    return render(
        request,
        "studio/content_hub.html",
        {
            "active_nav": "vip",
            "section_title": "پلن‌های عضویت و اشتراک ویژه (VIP)",
            "section_subtitle": "تعریف اشتراک‌های ماهانه و فصلی برای دسترسی یکپارچه به فایل‌ها",
            "section_icon": "crown",
            "hub_type": "vip",
            "form": form,
            "items": MembershipPlan.objects.all(),
        },
    )
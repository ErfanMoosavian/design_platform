import uuid
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils import timezone


def get_protected_storage():
    return FileSystemStorage(location=settings.PROTECTED_MEDIA_ROOT)


def generate_order_code():
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


class Category(models.Model):
    name = models.CharField(max_length=120, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(max_length=140, unique=True, allow_unicode=True, verbose_name="آدرس یکتا (اسلاگ)")
    icon = models.CharField(
        max_length=50,
        default="layers",
        verbose_name="نام آیکون وکتوری (Lucide)",
        help_text="مثلاً: book-open, layers, terminal, film, pen-tool",
    )
    description = models.TextField(blank=True, verbose_name="توضیح کوتاه")
    order = models.PositiveIntegerField(default=0, verbose_name="ترتیب نمایش")

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def __str__(self):
        return self.name


class Product(models.Model):
    PRODUCT_TYPE_CHOICES = [
        ("indesign", "قالب ایندیزاین (InDesign)"),
        ("photoshop", "قالب فتوشاپ (Photoshop)"),
        ("script", "اسکریپت و ابزار اتوماسیون"),
        ("video", "پریست و ابزار تدوین ویدیو"),
        ("vector", "وکتور و المان گرافیکی"),
        ("other", "سایر محصولات دیجیتال"),
    ]

    title = models.CharField(max_length=200, verbose_name="عنوان محصول")
    slug = models.SlugField(max_length=220, unique=True, allow_unicode=True, verbose_name="آدرس یکتا (اسلاگ)")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name="products",
        verbose_name="دسته‌بندی",
    )
    product_type = models.CharField(
        max_length=30,
        choices=PRODUCT_TYPE_CHOICES,
        default="indesign",
        verbose_name="نوع محصول",
    )
    short_description = models.CharField(max_length=300, verbose_name="توضیح کوتاه (برای کارت محصول)")
    description = models.TextField(verbose_name="توضیحات کامل و ویژگی‌ها")

    price = models.PositiveIntegerField(default=0, verbose_name="قیمت اصلی (تومان)")
    discount_price = models.PositiveIntegerField(blank=True, null=True, verbose_name="قیمت با تخفیف (تومان)")
    is_free = models.BooleanField(default=False, verbose_name="محصول رایگان است؟")
    is_vip_included = models.BooleanField(default=True, verbose_name="قابل دانلود برای اعضای ویژه (VIP)؟")

    software_compatibility = models.CharField(max_length=150, blank=True, verbose_name="نرم‌افزار و نسخه سازگار")
    file_format = models.CharField(max_length=100, blank=True, verbose_name="فرمت فایل‌ها")
    file_size = models.CharField(max_length=50, blank=True, verbose_name="حجم فایل")

    cover_image = models.ImageField(upload_to="previews/covers/", blank=True, null=True, verbose_name="تصویر اصلی محصول")
    preview_video = models.FileField(upload_to="previews/videos/", blank=True, null=True, verbose_name="ویدیو کوتاه پیش‌نمایش")
    before_image = models.ImageField(upload_to="previews/compare/", blank=True, null=True, verbose_name="تصویر «قبل»")
    after_image = models.ImageField(upload_to="previews/compare/", blank=True, null=True, verbose_name="تصویر «بعد»")

    downloadable_file = models.FileField(
        storage=get_protected_storage,
        upload_to="products/",
        blank=True,
        null=True,
        verbose_name="فایل اصلی قابل دانلود (محافظت‌شده - ZIP/RAR)",
    )

    is_featured = models.BooleanField(default=False, verbose_name="نمایش ویژه در صفحه اصلی")
    is_active = models.BooleanField(default=True, verbose_name="منتشر شده (فعال)")
    downloads_count = models.PositiveIntegerField(default=0, verbose_name="تعداد دانلود")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین ویرایش")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "محصول دیجیتال"
        verbose_name_plural = "محصولات دیجیتال"

    def __str__(self):
        return self.title

    @property
    def final_price(self):
        if self.is_free:
            return 0
        if self.discount_price is not None and self.discount_price < self.price:
            return self.discount_price
        return self.price

    @property
    def discount_percent(self):
        if self.is_free or not self.discount_price or self.price <= 0:
            return 0
        if self.discount_price >= self.price:
            return 0
        return int(round(((self.price - self.discount_price) / self.price) * 100))


class ProductUpdate(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="updates", verbose_name="محصول")
    version = models.CharField(max_length=30, verbose_name="شماره نسخه (مثلاً v1.2)")
    title = models.CharField(max_length=180, verbose_name="عنوان آپدیت")
    notes = models.TextField(verbose_name="تغییرات و بهبودها")
    released_at = models.DateTimeField(default=timezone.now, verbose_name="تاریخ انتشار نسخه")

    class Meta:
        ordering = ["-released_at"]
        verbose_name = "آپدیت و نسخه محصول"
        verbose_name_plural = "تاریخچه آپدیت محصولات"

    def __str__(self):
        return f"{self.product.title} - {self.version}"


class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews", verbose_name="محصول")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="product_reviews", verbose_name="کاربر")
    rating = models.PositiveSmallIntegerField(default=5, verbose_name="امتیاز (۱ تا ۵)")
    comment = models.TextField(verbose_name="دیدگاه یا پرسش")
    admin_reply = models.TextField(blank=True, default="", verbose_name="پاسخ استودیو")
    is_verified_buyer = models.BooleanField(default=False, verbose_name="خریدار تاییدشده")
    is_approved = models.BooleanField(default=True, verbose_name="تایید و نمایش عمومی")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "دیدگاه و پرسش"
        verbose_name_plural = "دیدگاه‌ها و پرسش‌ها"

    def __str__(self):
        return f"{self.user.username} -> {self.product.title}"


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wishlist_items", verbose_name="کاربر")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="wishlisted_by", verbose_name="محصول")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ذخیره")

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("user", "product")
        verbose_name = "علاقه‌مندی"
        verbose_name_plural = "علاقه‌مندی‌ها"

    def __str__(self):
        return f"{self.user.username} ❤ {self.product.title}"


class Coupon(models.Model):
    DISCOUNT_TYPE_CHOICES = [
        ("percent", "درصدی (%)"),
        ("fixed", "مبلغ ثابت (تومان)"),
    ]

    code = models.CharField(max_length=40, unique=True, verbose_name="کد تخفیف")
    discount_type = models.CharField(max_length=15, choices=DISCOUNT_TYPE_CHOICES, default="percent", verbose_name="نوع تخفیف")
    value = models.PositiveIntegerField(verbose_name="مقدار تخفیف (درصد یا تومان)")
    min_order_amount = models.PositiveIntegerField(default=0, verbose_name="حداقل مبلغ سبد (تومان)")
    max_uses = models.PositiveIntegerField(default=0, verbose_name="سقف تعداد استفاده (۰ = نامحدود)")
    used_count = models.PositiveIntegerField(default=0, verbose_name="تعداد استفاده‌شده")
    expires_at = models.DateTimeField(blank=True, null=True, verbose_name="تاریخ انقضا (اختیاری)")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ساخت")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "کد تخفیف"
        verbose_name_plural = "کدهای تخفیف"

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        suffix = "%" if self.discount_type == "percent" else " تومان"
        return f"{self.code} ({self.value:,}{suffix})"


class MembershipPlan(models.Model):
    name = models.CharField(max_length=120, verbose_name="عنوان پلن عضویت")
    duration_days = models.PositiveIntegerField(default=30, verbose_name="مدت اعتبار (روز)")
    price = models.PositiveIntegerField(verbose_name="قیمت اشتراک (تومان)")
    description = models.TextField(blank=True, verbose_name="مزایا و امکانات اشتراک")
    is_active = models.BooleanField(default=True, verbose_name="فعال")

    class Meta:
        ordering = ["price"]
        verbose_name = "پلن اشتراک ویژه (VIP)"
        verbose_name_plural = "پلن‌های اشتراک ویژه (VIP)"

    def __str__(self):
        return f"{self.name} ({self.duration_days} روزه)"


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "در انتظار پرداخت"),
        ("paid", "پرداخت شده (تایید نهایی)"),
        ("failed", "ناموفق"),
        ("canceled", "لغو شده"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders", verbose_name="کاربر خریدار")
    order_code = models.CharField(max_length=32, unique=True, default=generate_order_code, verbose_name="شماره سفارش")
    subtotal_amount = models.PositiveIntegerField(default=0, verbose_name="مبلغ قبل از تخفیف (تومان)")
    discount_amount = models.PositiveIntegerField(default=0, verbose_name="مبلغ تخفیف (تومان)")
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="کد تخفیف")
    total_amount = models.PositiveIntegerField(default=0, verbose_name="مبلغ نهایی (تومان)")
    wallet_topup_amount = models.PositiveIntegerField(default=0, verbose_name="مبلغ شارژ کیف پول (تومان)")
    cashback_awarded = models.PositiveIntegerField(default=0, verbose_name="هدیه کش‌بک واریزشده (تومان)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="وضعیت سفارش")
    gateway_name = models.CharField(max_length=40, default="sandbox", verbose_name="درگاه پرداخت")
    tracking_code = models.CharField(max_length=100, blank=True, default="", verbose_name="کد پیگیری")
    authority = models.CharField(max_length=120, blank=True, default="", verbose_name="شناسه تراکنش درگاه")
    ref_id = models.CharField(max_length=120, blank=True, default="", verbose_name="شماره مرجع بانکی (RefID)")
    is_fulfilled = models.BooleanField(default=False, verbose_name="تحویل خودکار انجام شده؟")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    paid_at = models.DateTimeField(blank=True, null=True, verbose_name="زمان پرداخت")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

    def __str__(self):
        return f"{self.order_code} - {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="سفارش")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="محصول")
    membership_plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="پلن اشتراک ویژه",
    )
    item_title = models.CharField(max_length=220, blank=True, default="", verbose_name="عنوان در لحظه خرید")
    price_at_purchase = models.PositiveIntegerField(verbose_name="قیمت در لحظه خرید (تومان)")

    class Meta:
        verbose_name = "آیتم سفارش"
        verbose_name_plural = "آیتم‌های سفارش"

    def __str__(self):
        label = self.item_title or (self.product.title if self.product else (self.membership_plan.name if self.membership_plan else "آیتم"))
        return f"{label} ({self.order.order_code})"


class UserSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="subscriptions", verbose_name="کاربر")
    plan = models.ForeignKey(MembershipPlan, on_delete=models.SET_NULL, null=True, verbose_name="پلن انتخابی")
    start_date = models.DateTimeField(default=timezone.now, verbose_name="تاریخ شروع")
    end_date = models.DateTimeField(verbose_name="تاریخ پایان")
    is_active = models.BooleanField(default=True, verbose_name="فعال است؟")

    class Meta:
        ordering = ["-end_date"]
        verbose_name = "اشتراک کاربر"
        verbose_name_plural = "اشتراک کاربران"

    def __str__(self):
        return f"{self.user.username} - {self.plan}"

    @property
    def remaining_days(self):
        delta = self.end_date - timezone.now()
        return max(delta.days, 0)


class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wallet", verbose_name="کاربر")
    balance = models.PositiveBigIntegerField(default=0, verbose_name="موجودی (تومان)")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین تغییر")

    class Meta:
        verbose_name = "کیف پول کاربر"
        verbose_name_plural = "کیف پول کاربران"

    def __str__(self):
        return f"{self.user.username} ({self.balance:,} تومان)"


class WalletTransaction(models.Model):
    TX_TYPE_CHOICES = [
        ("deposit", "شارژ کیف پول"),
        ("purchase", "خرید از فروشگاه"),
        ("refund", "بازگشت وجه"),
        ("bonus", "هدیه کش‌بک"),
    ]

    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="transactions", verbose_name="کیف پول")
    amount = models.PositiveBigIntegerField(verbose_name="مبلغ (تومان)")
    tx_type = models.CharField(max_length=20, choices=TX_TYPE_CHOICES, verbose_name="نوع تراکنش")
    description = models.CharField(max_length=255, verbose_name="شرح تراکنش")
    reference = models.CharField(max_length=100, blank=True, default="", verbose_name="شناسه مرجع")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "تراکنش کیف پول"
        verbose_name_plural = "تراکنش‌های کیف پول"

    def __str__(self):
        return f"{self.wallet.user.username} | {self.get_tx_type_display()} | {self.amount:,}"


class Article(models.Model):
    title = models.CharField(max_length=220, verbose_name="عنوان مقاله")
    slug = models.SlugField(max_length=240, unique=True, allow_unicode=True, verbose_name="آدرس یکتا (اسلاگ)")
    cover_image = models.ImageField(upload_to="previews/articles/", blank=True, null=True, verbose_name="تصویر کاور مقاله")
    summary = models.CharField(max_length=320, verbose_name="خلاصه مقاله")
    content = models.TextField(verbose_name="متن کامل مقاله")
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="نویسنده")
    reading_time = models.PositiveIntegerField(default=5, verbose_name="زمان مطالعه (دقیقه)")
    is_published = models.BooleanField(default=True, verbose_name="منتشر شده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ انتشار")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "مقاله گرافیکی"
        verbose_name_plural = "مقالات و مجله"

    def __str__(self):
        return self.title


class Course(models.Model):
    LEVEL_CHOICES = [
        ("beginner", "مقدماتی"),
        ("intermediate", "متوسط"),
        ("advanced", "پیشرفته"),
        ("all", "مقدماتی تا پیشرفته"),
    ]

    title = models.CharField(max_length=220, verbose_name="عنوان دوره")
    slug = models.SlugField(max_length=240, unique=True, allow_unicode=True, verbose_name="آدرس یکتا (اسلاگ)")
    cover_image = models.ImageField(upload_to="previews/courses/", blank=True, null=True, verbose_name="تصویر کاور دوره")
    intro_video = models.FileField(upload_to="previews/courses/intros/", blank=True, null=True, verbose_name="ویدیوی معرفی دوره")
    short_description = models.CharField(max_length=300, verbose_name="توضیح کوتاه")
    description = models.TextField(verbose_name="سرفصل‌ها و توضیحات کامل")
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="all", verbose_name="سطح دوره")
    price = models.PositiveIntegerField(default=0, verbose_name="شهریه دوره (تومان)")
    discount_price = models.PositiveIntegerField(blank=True, null=True, verbose_name="شهریه با تخفیف (تومان)")
    is_vip_included = models.BooleanField(default=False, verbose_name="شامل اشتراک ویژه (VIP)؟")
    is_published = models.BooleanField(default=True, verbose_name="منتشر شده")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "دوره آموزشی"
        verbose_name_plural = "دوره‌های آموزشی"

    def __str__(self):
        return self.title


class CourseLesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons", verbose_name="دوره مرتبط")
    title = models.CharField(max_length=200, verbose_name="عنوان جلسه")
    order = models.PositiveIntegerField(default=1, verbose_name="شماره جلسه")
    video_file = models.FileField(
        storage=get_protected_storage,
        upload_to="courses/lessons/",
        blank=True,
        null=True,
        verbose_name="فایل ویدیوی جلسه (محافظت‌شده)",
    )
    video_url = models.URLField(blank=True, verbose_name="یا لینک استریم ویدیو")
    duration_minutes = models.PositiveIntegerField(default=15, verbose_name="مدت زمان (دقیقه)")
    is_free_preview = models.BooleanField(default=False, verbose_name="پیش‌نمایش رایگان باشد؟")

    class Meta:
        ordering = ["order"]
        verbose_name = "جلسه دوره"
        verbose_name_plural = "جلسات دوره"

    def __str__(self):
        return f"{self.order}. {self.title}"
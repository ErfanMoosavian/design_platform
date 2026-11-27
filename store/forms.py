import uuid
from django import forms
from django.contrib.auth.models import User
from django.utils.text import slugify
from .models import (
    Article,
    Category,
    Coupon,
    Course,
    MembershipPlan,
    Product,
    ProductReview,
    ProductUpdate,
)


def make_unique_slug(model_cls, title, current_pk=None):
    base_slug = slugify(title, allow_unicode=True) or f"item-{uuid.uuid4().hex[:6]}"
    slug = base_slug
    qs = model_cls.objects.all()
    if current_pk:
        qs = qs.exclude(pk=current_pk)
    while qs.filter(slug=slug).exists():
        slug = f"{base_slug}-{uuid.uuid4().hex[:4]}"
    return slug


GLASS_INPUT = (
    "w-full rounded-xl bg-white/[0.04] border border-white/10 px-4 py-3 text-sm text-white "
    "placeholder-slate-400 focus:outline-none focus:border-indigo-400/70 focus:bg-white/[0.07] "
    "transition-all"
)
GLASS_SELECT = (
    "w-full rounded-xl bg-[#0f1322] border border-white/10 px-4 py-3 text-sm text-white "
    "focus:outline-none focus:border-indigo-400/70 transition-all"
)
GLASS_FILE = (
    "block w-full text-xs text-slate-300 file:ml-4 file:py-2.5 file:px-4 file:rounded-xl "
    "file:border-0 file:text-xs file:font-semibold file:bg-indigo-500/20 file:text-indigo-200 "
    "hover:file:bg-indigo-500/30 cursor-pointer rounded-xl border border-dashed border-white/15 "
    "bg-white/[0.02] p-2 transition-all"
)
GLASS_CHECK = (
    "w-4 h-4 rounded border-white/20 bg-white/10 text-indigo-500 "
    "focus:ring-indigo-500/40 focus:ring-offset-0 cursor-pointer"
)
PUBLIC_INPUT = "w-full rounded-2xl glass-input px-4 py-3.5 text-sm"


class CustomerRegisterForm(forms.Form):
    username = forms.CharField(
        max_length=40,
        label="نام کاربری (انگلیسی)",
        widget=forms.TextInput(attrs={"class": PUBLIC_INPUT, "placeholder": "مثلاً: ali_designer", "dir": "ltr"}),
    )
    email = forms.EmailField(
        label="ایمیل (برای رسید خرید و بازیابی)",
        widget=forms.EmailInput(attrs={"class": PUBLIC_INPUT, "placeholder": "you@example.com", "dir": "ltr"}),
    )
    password1 = forms.CharField(
        min_length=6,
        label="رمز عبور (حداقل ۶ کاراکتر)",
        widget=forms.PasswordInput(attrs={"class": PUBLIC_INPUT, "placeholder": "••••••••", "dir": "ltr"}),
    )
    password2 = forms.CharField(
        min_length=6,
        label="تکرار رمز عبور",
        widget=forms.PasswordInput(attrs={"class": PUBLIC_INPUT, "placeholder": "••••••••", "dir": "ltr"}),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("این نام کاربری قبلاً ثبت شده است؛ نام دیگری انتخاب کنید.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("حسابی با این ایمیل وجود دارد؛ می‌توانید وارد شوید.")
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password1") and cleaned.get("password2") and cleaned["password1"] != cleaned["password2"]:
            self.add_error("password2", "رمز عبور و تکرار آن یکسان نیستند.")
        return cleaned


class ProductReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(5, "۵ ستاره — عالی"), (4, "۴ ستاره — خیلی خوب"), (3, "۳ ستاره — خوب"), (2, "۲ ستاره — متوسط"), (1, "۱ ستاره — ضعیف")],
        initial=5,
        label="امتیاز شما",
        widget=forms.Select(attrs={"class": "w-full rounded-2xl glass-select px-4 py-3 text-xs sm:text-sm"}),
    )

    class Meta:
        model = ProductReview
        fields = ["rating", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={
                "class": PUBLIC_INPUT,
                "rows": 3,
                "placeholder": "نظر، تجربه استفاده یا سوال خود درباره این محصول را بنویسید...",
            }),
        }


class ProductForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False,
        allow_unicode=True,
        label="آدرس یکتا (اختیاری - خودکار ساخته می‌شود)",
        widget=forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "خالی بگذارید تا خودکار ساخته شود"}),
    )

    class Meta:
        model = Product
        fields = [
            "title", "slug", "category", "product_type", "short_description", "description",
            "price", "discount_price", "is_free", "is_vip_included",
            "software_compatibility", "file_format", "file_size",
            "cover_image", "preview_video", "before_image", "after_image", "downloadable_file",
            "is_featured", "is_active",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: قالب کاتالوگ مینیمال شرکتی"}),
            "category": forms.Select(attrs={"class": GLASS_SELECT}),
            "product_type": forms.Select(attrs={"class": GLASS_SELECT}),
            "short_description": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "توضیح کوتاه برای کارت محصول"}),
            "description": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 5, "placeholder": "جزئیات کامل محصول..."}),
            "price": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: 290000"}),
            "discount_price": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "خالی = بدون تخفیف"}),
            "software_compatibility": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: Adobe InDesign CC 2022+"}),
            "file_format": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: INDD, IDML, JSX"}),
            "file_size": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: 45 مگابایت"}),
            "cover_image": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "image/*"}),
            "preview_video": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "video/*"}),
            "before_image": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "image/*"}),
            "after_image": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "image/*"}),
            "downloadable_file": forms.ClearableFileInput(attrs={"class": GLASS_FILE}),
            "is_free": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
            "is_vip_included": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
            "is_featured": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
            "is_active": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = make_unique_slug(Product, instance.title, instance.pk)
        if commit:
            instance.save()
        return instance


class ProductUpdateForm(forms.ModelForm):
    class Meta:
        model = ProductUpdate
        fields = ["version", "title", "notes"]
        widgets = {
            "version": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: v1.3", "dir": "ltr"}),
            "title": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "عنوان آپدیت..."}),
            "notes": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 3, "placeholder": "توضیح تغییرات و رفع باگ‌ها..."}),
        }


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ["code", "discount_type", "value", "min_order_amount", "max_uses", "is_active"]
        widgets = {
            "code": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: OFF30", "dir": "ltr"}),
            "discount_type": forms.Select(attrs={"class": GLASS_SELECT}),
            "value": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "درصد (مثلاً 20) یا مبلغ (مثلاً 50000)"}),
            "min_order_amount": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "0 = بدون حداقل"}),
            "max_uses": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "0 = نامحدود"}),
            "is_active": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
        }


class CategoryForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False,
        allow_unicode=True,
        widget=forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "خودکار ساخته می‌شود"}),
    )

    class Meta:
        model = Category
        fields = ["name", "slug", "icon", "order", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: موکاپ‌های سه‌بعدی"}),
            "icon": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "نام آیکون Lucide"}),
            "order": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "0"}),
            "description": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 2, "placeholder": "توضیح کوتاه..."}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = make_unique_slug(Category, instance.name, instance.pk)
        if commit:
            instance.save()
        return instance


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "summary", "content", "reading_time", "cover_image", "is_published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "عنوان مقاله گرافیکی..."}),
            "summary": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "خلاصه یک‌خطی"}),
            "content": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 5, "placeholder": "متن کامل مقاله..."}),
            "reading_time": forms.NumberInput(attrs={"class": GLASS_INPUT}),
            "cover_image": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "image/*"}),
            "is_published": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = make_unique_slug(Article, instance.title, instance.pk)
        if commit:
            instance.save()
        return instance


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "level", "price", "discount_price", "short_description", "description", "cover_image", "is_vip_included", "is_published"]
        widgets = {
            "title": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "عنوان دوره آموزشی..."}),
            "level": forms.Select(attrs={"class": GLASS_SELECT}),
            "price": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "شهریه به تومان"}),
            "discount_price": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "تخفیف (اختیاری)"}),
            "short_description": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "توضیح کوتاه دوره"}),
            "description": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 4, "placeholder": "سرفصل‌ها..."}),
            "cover_image": forms.ClearableFileInput(attrs={"class": GLASS_FILE, "accept": "image/*"}),
            "is_vip_included": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
            "is_published": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = make_unique_slug(Course, instance.title, instance.pk)
        if commit:
            instance.save()
        return instance


class MembershipPlanForm(forms.ModelForm):
    class Meta:
        model = MembershipPlan
        fields = ["name", "duration_days", "price", "description", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": GLASS_INPUT, "placeholder": "مثلاً: اشتراک طلایی ۳ ماهه"}),
            "duration_days": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "90"}),
            "price": forms.NumberInput(attrs={"class": GLASS_INPUT, "placeholder": "قیمت به تومان"}),
            "description": forms.Textarea(attrs={"class": GLASS_INPUT, "rows": 3, "placeholder": "مزایای این پلن..."}),
            "is_active": forms.CheckboxInput(attrs={"class": GLASS_CHECK}),
        }
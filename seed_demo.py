import io
import os
import zipfile
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw

from store.models import (
    Article,
    Category,
    Coupon,
    Course,
    MembershipPlan,
    Product,
    ProductReview,
    ProductUpdate,
    Wallet,
)

User = get_user_model()


def make_gradient_cover(color_a, color_b, accent, width=960, height=600):
    img = Image.new("RGB", (width, height), color_a)
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / max(height - 1, 1)
        r = int(color_a[0] * (1 - t) + color_b[0] * t)
        g = int(color_a[1] * (1 - t) + color_b[1] * t)
        b = int(color_a[2] * (1 - t) + color_b[2] * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Subtle geometric studio accents
    draw.ellipse([width - 340, -100, width + 80, 320], outline=accent, width=4)
    draw.ellipse([-120, height - 300, 280, height + 100], outline=accent, width=3)
    draw.rounded_rectangle([80, 90, width - 80, height - 90], radius=32, outline=(255, 255, 255), width=2)
    draw.rounded_rectangle([120, 140, 420, 210], radius=16, fill=accent)
    draw.rounded_rectangle([120, 240, 680, 270], radius=10, fill=(235, 240, 255))
    draw.rounded_rectangle([120, 295, 560, 320], radius=10, fill=(190, 205, 235))
    draw.rounded_rectangle([120, 380, 310, 440], radius=14, fill=(255, 255, 255))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_demo_zip_bytes(title):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("README.txt", f"Demo package for: {title}\nCreative Studio Local Preview\n")
    return buf.getvalue()


def main():
    # Ensure default admin and demo customer exist when DB is fresh
    admin_user, admin_created = User.objects.get_or_create(
        username="admin",
        defaults={"email": "admin@studio.local", "is_staff": True, "is_superuser": True},
    )
    if admin_created:
        admin_user.set_password("admin1234")
        admin_user.save()
        print("[SEED] Admin created -> username: admin | password: admin1234")

    demo_user, demo_created = User.objects.get_or_create(
        username="demo",
        defaults={"email": "demo@studio.local"},
    )
    if demo_created:
        demo_user.set_password("demo1234")
        demo_user.save()
        Wallet.objects.get_or_create(user=demo_user, defaults={"balance": 500000})
        print("[SEED] Demo customer created -> username: demo | password: demo1234")

    # Skip seeding catalog if products already exist
    if Product.objects.exists():
        print("[SEED] Database already has products; skipping demo seed.")
        return

    print("[SEED] Fresh database detected. Creating demo catalog...")

    cats_data = [
        ("قالب ایندیزاین", "indesign-templates", "book-open", "قالب‌های استاندارد کاتالوگ، مجله و گزارش سالانه", 1),
        ("اسکریپت و اتوماسیون", "automation-scripts", "terminal", "اسکریپت‌های هوشمند ExtendScript برای سرعت‌بخشی به طراحی", 2),
        ("قالب فتوشاپ و موکاپ", "photoshop-mockups", "layers", "پکیج‌های سوشال مدیا و موکاپ‌های حرفه‌ای لایه‌باز", 3),
        ("تدوین و گرافیک", "video-and-vector", "film", "پریست رنگ، موشن و المان‌های وکتوری", 4),
    ]
    cat_map = {}
    for name, slug, icon, desc, order in cats_data:
        cat, _ = Category.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "icon": icon, "description": desc, "order": order},
        )
        cat_map[slug] = cat

    products_data = [
        {
            "title": "قالب کاتالوگ مینیمال شرکتی (۴۸ صفحه)",
            "slug": "minimal-corporate-catalog",
            "category": cat_map["indesign-templates"],
            "product_type": "indesign",
            "short_description": "گریدبندی استاندارد ۱۲ ستونه، استایل پاراگراف فارسی و آماده چاپ CMYK.",
            "description": "قالب حرفه‌ای کاتالوگ و پروفایل شرکتی ویژه Adobe InDesign با پشتیبانی کامل از راست‌به‌چپ فارسی، صفحه‌آرایی خودکار و فایل راهنمای نصب.",
            "price": 390000,
            "discount_price": 290000,
            "is_free": False,
            "is_vip_included": True,
            "software_compatibility": "Adobe InDesign CC 2022+",
            "file_format": "INDD, IDML",
            "file_size": "48 مگابایت",
            "is_featured": True,
            "palette": ((18, 24, 58), (62, 46, 130), (99, 102, 241)),
        },
        {
            "title": "اسکریپت تبدیل هوشمند اکسل به جدول ایندیزاین",
            "slug": "excel-to-indesign-script",
            "category": cat_map["automation-scripts"],
            "product_type": "script",
            "short_description": "صفحه‌آرایی خودکار صدها ردیف جدول و اعمال استایل فارسی در چند ثانیه.",
            "description": "با این اسکریپت ExtendScript فایل‌های اکسل و CSV را بدون به‌هم‌ریختگی اعداد فارسی و با اعمال خودکار Cell Style وارد ایندیزاین کنید.",
            "price": 450000,
            "discount_price": None,
            "is_free": False,
            "is_vip_included": True,
            "software_compatibility": "InDesign CC 2020 - 2026",
            "file_format": "JSX, PDF",
            "file_size": "6 مگابایت",
            "is_featured": True,
            "palette": ((8, 42, 48), (15, 118, 110), (16, 185, 129)),
        },
        {
            "title": "پکیج ۳۰ پست و استوری مینیمال اینستاگرام",
            "slug": "minimal-social-pack-psd",
            "category": cat_map["photoshop-mockups"],
            "product_type": "photoshop",
            "short_description": "فایل‌های لایه‌باز Smart Object با تایپوگرافی استاندارد فارسی.",
            "description": "مجموعه کامل ۳۰ قالب پست و استوری فتوشاپ مناسب برندها، استودیوهای طراحی و فروشگاه‌های آنلاین با قابلیت ویرایش سریع رنگ و عکس.",
            "price": 240000,
            "discount_price": 180000,
            "is_free": False,
            "is_vip_included": True,
            "software_compatibility": "Adobe Photoshop CC 2021+",
            "file_format": "PSD",
            "file_size": "125 مگابایت",
            "is_featured": True,
            "palette": ((46, 16, 68), (126, 34, 206), (236, 72, 153)),
        },
        {
            "title": "اسکریپت رایگان اصلاح نیم‌فاصله و اعداد فارسی",
            "slug": "free-persian-typography-fixer",
            "category": cat_map["automation-scripts"],
            "product_type": "script",
            "short_description": "ابزار رایگان برای یکدست‌سازی علائم نگارشی و تبدیل اعداد در ایندیزاین.",
            "description": "این اسکریپت رایگان به صورت خودکار نیم‌فاصله‌ها، گیومه‌ها، فاصله قبل از علائم نگارشی و اعداد فارسی را در کل سند اصلاح می‌کند.",
            "price": 0,
            "discount_price": None,
            "is_free": True,
            "is_vip_included": True,
            "software_compatibility": "Adobe InDesign CC+",
            "file_format": "JSX",
            "file_size": "2 مگابایت",
            "is_featured": True,
            "palette": ((15, 23, 42), (30, 64, 175), (6, 182, 212)),
        },
        {
            "title": "مجموعه LUT سینمایی برای پریمیر و داوینچی",
            "slug": "cinematic-lut-pack",
            "category": cat_map["video-and-vector"],
            "product_type": "video",
            "short_description": "۲۰ پریست اصلاح رنگ حرفه‌ای با فرمت استاندارد CUBE.",
            "description": "پکیج اصلاح رنگ سینمایی مناسب ویدیوهای تبلیغاتی، معرفی محصول و ریلز با حفظ رنگ طبیعی پوست.",
            "price": 320000,
            "discount_price": 250000,
            "is_free": False,
            "is_vip_included": True,
            "software_compatibility": "Premiere Pro / DaVinci",
            "file_format": "CUBE",
            "file_size": "18 مگابایت",
            "is_featured": False,
            "palette": ((58, 22, 18), (180, 83, 9), (245, 158, 11)),
        },
        {
            "title": "قالب مجله معماری و دکوراسیون (۶۴ صفحه)",
            "slug": "architecture-magazine-indd",
            "category": cat_map["indesign-templates"],
            "product_type": "indesign",
            "short_description": "صفحه‌آرایی مدرن با مسترپیج‌های متنوع و تیترهای مجله‌ای.",
            "description": "قالب کامل مجله و گزارش دوره‌ای با ۶۴ صفحه آماده، گرید خط‌پایه دقیق و چیدمان اختصاصی برای پروژه‌های معماری و طراحی.",
            "price": 490000,
            "discount_price": 390000,
            "is_free": False,
            "is_vip_included": True,
            "software_compatibility": "Adobe InDesign CC 2022+",
            "file_format": "INDD, IDML",
            "file_size": "62 مگابایت",
            "is_featured": True,
            "palette": ((17, 24, 39), (55, 65, 81), (129, 140, 248)),
        },
    ]

    created_products = []
    for idx, pdata in enumerate(products_data, start=1):
        palette = pdata.pop("palette")
        prod = Product.objects.create(**pdata)
        cover_bytes = make_gradient_cover(*palette)
        prod.cover_image.save(f"demo_cover_{idx:02d}.png", ContentFile(cover_bytes), save=False)
        prod.downloadable_file.save(f"demo_file_{idx:02d}.zip", ContentFile(make_demo_zip_bytes(prod.title)), save=False)
        prod.save()
        created_products.append(prod)

        ProductUpdate.objects.create(
            product=prod,
            version="v1.0",
            title="انتشار اولیه نسخه استاندارد",
            notes="انتشار نسخه کامل با پشتیبانی راست‌به‌چپ فارسی و راهنمای استفاده.",
        )
        ProductUpdate.objects.create(
            product=prod,
            version="v1.2",
            title="بهینه‌سازی و سازگاری با نسخه ۲۰۲۶",
            notes="بهبود ساختار لایه‌ها و افزایش سرعت اجرا در نسخه‌های جدید Adobe CC.",
        )

    if created_products:
        ProductReview.objects.create(
            product=created_products[0],
            user=demo_user,
            rating=5,
            comment="گریدبندی و استایل‌ها خیلی تمیز و اصولی چیده شده، سرعت تحویل پروژه‌ام رو چند برابر کرد.",
            admin_reply="ممنون از همراهی شما! آپدیت بعدی هم به صورت رایگان در دسترس خواهد بود.",
            is_verified_buyer=True,
            is_approved=True,
        )

    Coupon.objects.get_or_create(
        code="WELCOME20",
        defaults={"discount_type": "percent", "value": 20, "min_order_amount": 0, "max_uses": 0, "is_active": True},
    )

    plans = [
        ("اشتراک ویژه ۱ ماهه", 30, 390000, "دسترسی نامحدود به تمام فایل‌های VIP به مدت ۳۰ روز + پشتیبانی فنی"),
        ("اشتراک طلایی ۳ ماهه", 90, 990000, "بهترین انتخاب برای طراحان پرکار؛ دانلود آزاد تمام قالب‌ها و اسکریپت‌ها"),
        ("اشتراک استودیو ۱ ساله", 365, 2900000, "دسترسی یک‌ساله به کل آرشیو و تمام آپدیت‌های آینده بدون محدودیت"),
    ]
    for name, days, price, desc in plans:
        MembershipPlan.objects.get_or_create(
            name=name,
            defaults={"duration_days": days, "price": price, "description": desc, "is_active": True},
        )

    Course.objects.get_or_create(
        slug="indesign-automation-masterclass",
        defaults={
            "title": "دوره جامع صفحه‌آرایی حرفه‌ای و اتوماسیون در ایندیزاین",
            "short_description": "از گریدبندی اصولی تا نوشتن اسکریپت‌های کاربردی برای پروژه‌های واقعی.",
            "description": "در این دوره پروژه-محور تمام اصول طراحی کاتالوگ، گزارش سالانه و خودکارسازی کارهای تکراری در ایندیزاین را یاد می‌گیرید.",
            "level": "all",
            "price": 1200000,
            "discount_price": 890000,
            "is_vip_included": True,
            "is_published": True,
        },
    )

    Article.objects.get_or_create(
        slug="typography-grid-guide",
        defaults={
            "title": "اصول طلایی گریدبندی و تایپوگرافی فارسی در کاتالوگ‌های مدرن",
            "summary": "چطور با انتخاب درست اندازه فونت، فاصله خطوط و حاشیه‌ها یک کاتالوگ لوکس طراحی کنیم.",
            "content": "تایپوگرافی فارسی در صفحه‌آرایی حرفه‌ای نیازمند توجه ویژه به خط پایه، وزن فونت و فضای سفید است. استفاده از گرید ۱۲ ستونه به شما آزادی عمل بی‌نظیری برای ترکیب متن و تصویر می‌دهد.",
            "author": admin_user,
            "reading_time": 6,
            "is_published": True,
        },
    )

    print("[SEED] Demo data created cleanly!")


if __name__ == "__main__":
    main()

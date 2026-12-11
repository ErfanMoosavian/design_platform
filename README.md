# استودیو خلاق (Creative Studio) — پلتفرم قالب، اسکریپت و آموزش گرافیک

پلتفرم یکپارچه فروش فایل‌های دیجیتال، اسکریپت‌های اتوماسیون، دوره‌های آموزشی و مجله گرافیکی ساخته شده با **Django**، **Tailwind CSS**، **HTMX**، **Alpine.js** و **GSAP**.

## اجرای سریع و یک‌کلیکی روی ویندوز (برای سیستم جدید)

**پیش‌نیازها:** نصب **Python 3.11/3.12** (با فعال بودن `Add Python to PATH`) و **Git**.

کافی است پنجره **PowerShell** را باز کنید و فقط همین یک دستور را کپی و اجرا کنید (خودش پروژه را دانلود می‌کند، محیط مجازی و کتابخانه‌ها را نصب می‌کند، دیتابیس نمونه را می‌سازد و مرورگر را باز می‌کند):

```powershell
cd $env:USERPROFILE\Desktop; if (-not (Test-Path design_platform)) { git clone https://github.com/erfanmoosavian/design_platform.git }; cd design_platform; git pull; powershell -ExecutionPolicy Bypass -File .\start.ps1
```

### اطلاعات ورود آماده (نسخه دمو)
* **آدرس سایت:** `http://127.0.0.1:8000/`
* **پنل مدیریت استودیو (`/studio/`):** نام کاربری `admin` | رمز عبور `admin1234`
* **حساب تست مشتری (`/account/`):** نام کاربری `demo` | رمز عبور `demo1234` (با ۵۰۰ هزار تومان موجودی کیف پول)
* **کد تخفیف نمونه:** `WELCOME20` (۲۰٪ تخفیف)

---

# Creative Studio — Digital Assets, Scripts & Learning Platform

Unified Django storefront for design templates, automation scripts, courses, and articles powered by **Django**, **Tailwind CSS**, **HTMX**, **Alpine.js**, and **GSAP**.

## One-Command Local Setup (Windows PowerShell)

**Prerequisites:** Install **Python 3.11/3.12** (check `Add Python to PATH`) and **Git**.

Open **PowerShell** and run this single command. It automatically clones/updates the repo, creates `.venv`, installs dependencies, runs migrations, seeds demo data with covers, launches the server, and opens your browser:

```powershell
cd $env:USERPROFILE\Desktop; if (-not (Test-Path design_platform)) { git clone https://github.com/erfanmoosavian/design_platform.git }; cd design_platform; git pull; powershell -ExecutionPolicy Bypass -File .\start.ps1
```

### Demo Credentials & URLs
* **Storefront:** `http://127.0.0.1:8000/`
* **Studio Admin (`/studio/`):** `admin` / `admin1234`
* **Demo Customer (`/account/`):** `demo` / `demo1234` (pre-loaded wallet balance)
* **Sample Coupon:** `WELCOME20` (20% off)

### Key Features
* Live HTMX search and filtering across categories and product types
* Product detail pages with media previews, before/after slider, changelog, and verified-buyer reviews
* Customer dashboard with secure downloads, wishlist, wallet top-up, 5% cashback, and Jalali dates
* Custom Studio panel (`/studio/`) for managing products, orders, coupons, reviews, courses, articles, and VIP plans

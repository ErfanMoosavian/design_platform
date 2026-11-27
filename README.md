# Creative Studio - Design Platform

Django platform for digital assets, automation scripts, courses, and magazine.

## Local Setup on a New Machine
1. Install Python 3.11 or 3.12 and Git.
2. Clone the repo:
git clone https://github.com/erfanmoosavian/design_platform.git
cd design_platform
3. Create virtual environment and install packages:
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install django django-jazzmin django-browser-reload pillow jdatetime
4. Run migrations and create superuser:
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
5. Start the server:
.\.venv\Scripts\python.exe run.py

---

# استودیو خلاق - پلتفرم قالب، اسکریپت و آموزش گرافیک

پلتفرم جنگو برای فروش فایل‌های دیجیتال، اسکریپت‌های اتوماسیون، دوره‌ها و مجله گرافیکی.

## راهنمای اجرا روی یک سیستم جدید (لوکال)
۱. پایتون ۳.۱۱ یا ۳.۱۲ و گیت را نصب کنید.
۲. مخزن را کلون کنید:
git clone https://github.com/erfanmoosavian/design_platform.git
cd design_platform
۳. محیط مجازی بسازید و کتابخانه‌ها را نصب کنید:
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install django django-jazzmin django-browser-reload pillow jdatetime
۴. مایگریشن‌ها را اجرا کنید و حساب ادمین بسازید:
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
۵. سرور را اجرا کنید:
.\.venv\Scripts\python.exe run.py

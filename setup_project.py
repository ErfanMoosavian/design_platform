import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd):
    print(f"\n>>> در حال اجرا: {' '.join(str(c) for c in cmd)}")
    subprocess.run(cmd, check=True)


def main():
    base_dir = Path.cwd()
    venv_dir = base_dir / ".venv"

    # ۱. ساخت محیط مجازی پایتون (Virtual Environment)
    if not venv_dir.exists():
        run_command([sys.executable, "-m", "venv", str(venv_dir)])

    # مسیر پایتون داخل محیط مجازی (سازگار با ویندوز و مک)
    if os.name == "nt":
        venv_python = venv_dir / "Scripts" / "python.exe"
    else:
        venv_python = venv_dir / "bin" / "python"

    # ۲. به‌روزرسانی pip و نصب پکیج‌های ضروری پروژه
    run_command([str(venv_python), "-m", "pip", "install", "--upgrade", "pip"])
    run_command([str(venv_python), "-m", "pip", "install", "django", "django-jazzmin", "pillow"])

    # ۳. ساخت پروژه اصلی جنگو و اپلیکیشن فروشگاه
    if not (base_dir / "manage.py").exists():
        run_command([str(venv_python), "-m", "django", "startproject", "config", "."])

    if not (base_dir / "store").exists():
        run_command([str(venv_python), "manage.py", "startapp", "store"])

    # ۴. ساخت پوشه‌های استاندارد قالب‌ها، فایل‌های استاتیک و فایل‌های محافظت‌شده
    folders = [
        "templates/store",
        "static/css",
        "static/js",
        "media/previews",
        "protected_files",
    ]
    for folder in folders:
        (base_dir / folder).mkdir(parents=True, exist_ok=True)

    # ۵. ساخت دیتابیس اولیه
    run_command([str(venv_python), "manage.py", "migrate"])

    print("\n✅ همه چیز با موفقیت آماده شد!")
    print("حالا می‌توانید سرور را روشن کنید و وارد مرحله بعدی شوید.")


if __name__ == "__main__":
    main()
import os
from django.contrib.auth.models import User

IMPERSONATOR_SESSION_KEY = "dp_impersonator_admin_id"


def get_test_customer_config():
    return {
        "username": os.environ.get("TEST_CUSTOMER_USERNAME", "test_customer"),
        "email": os.environ.get("TEST_CUSTOMER_EMAIL", "test.customer@studio.local"),
        "default_password": os.environ.get("TEST_CUSTOMER_PASSWORD", "StudioTest@2026"),
    }


def get_or_create_test_customer():
    """
    همیشه وجود یک حساب مشتری عادی (غیرمدیر) را برای تست در لوکال و سرور آنلاین تضمین می‌کند.
    """
    cfg = get_test_customer_config()
    user, created = User.objects.get_or_create(
        username=cfg["username"],
        defaults={
            "email": cfg["email"],
            "first_name": "مشتری",
            "last_name": "تست",
            "is_staff": False,
            "is_superuser": False,
            "is_active": True,
        },
    )
    if created:
        user.set_password(cfg["default_password"])
        user.save()
    else:
        # اطمینان دائمی از اینکه این حساب هرگز دسترسی ادمین نداشته باشد
        changed = False
        if user.is_staff or user.is_superuser or not user.is_active:
            user.is_staff = False
            user.is_superuser = False
            user.is_active = True
            changed = True
        if changed:
            user.save(update_fields=["is_staff", "is_superuser", "is_active"])
    return user, created
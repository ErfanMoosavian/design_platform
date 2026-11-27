from django.core.management.base import BaseCommand
from store.services.test_account import get_or_create_test_customer, get_test_customer_config


class Command(BaseCommand):
    help = "ایجاد یا اطمینان از وجود حساب دائمی مشتری تست (مناسب لوکال و محیط آنلاین)"

    def handle(self, *args, **options):
        user, created = get_or_create_test_customer()
        cfg = get_test_customer_config()
        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f"[CREATED] Test customer '{user.username}' ready. Initial password: {cfg['default_password']}"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f"[OK] Permanent test customer '{user.username}' is active.")
            )
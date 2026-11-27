from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("store.urls")),
]

if getattr(settings, "AZ_GATEWAYS_ENABLED", False):
    from azbankgateways.urls import az_bank_gateways_urls
    urlpatterns.append(path("bankgateways/", az_bank_gateways_urls()))

if settings.DEBUG:
    urlpatterns += [
        path("__reload__/", include("django_browser_reload.urls")),
    ]
    # فقط پیش‌نمایش‌های عمومی (media) لینک مستقیم دارند؛ protected_files کاملاً قفل است.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
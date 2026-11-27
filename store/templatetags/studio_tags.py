import jdatetime
from django import template
from django.utils import timezone

register = template.Library()

PERSIAN_MONTHS = [
    "", "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]


@register.filter
def toman(value):
    try:
        return f"{int(value):,}"
    except (ValueError, TypeError):
        return "0"


@register.filter
def jalali(value):
    if not value:
        return "—"
    try:
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        jd = jdatetime.datetime.fromgregorian(datetime=value)
        return f"{jd.day} {PERSIAN_MONTHS[jd.month]} {jd.year}"
    except Exception:
        return str(value)


@register.filter
def jalali_datetime(value):
    if not value:
        return "—"
    try:
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        jd = jdatetime.datetime.fromgregorian(datetime=value)
        return f"{jd.day} {PERSIAN_MONTHS[jd.month]} {jd.year} - {jd.hour:02d}:{jd.minute:02d}"
    except Exception:
        return str(value)
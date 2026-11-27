from django.contrib import admin
from .models import (
    Article,
    Category,
    Coupon,
    Course,
    CourseLesson,
    MembershipPlan,
    Order,
    OrderItem,
    Product,
    ProductReview,
    ProductUpdate,
    UserSubscription,
    Wallet,
    WalletTransaction,
    WishlistItem,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


class ProductUpdateInline(admin.TabularInline):
    model = ProductUpdate
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "product_type", "price", "discount_price", "is_vip_included", "is_featured", "is_active")
    list_filter = ("category", "product_type", "is_vip_included", "is_featured", "is_active", "is_free")
    search_fields = ("title", "short_description", "software_compatibility", "file_format")
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ("is_featured", "is_active")
    inlines = [ProductUpdateInline]


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "is_verified_buyer", "is_approved", "created_at")
    list_filter = ("is_verified_buyer", "is_approved", "rating")
    search_fields = ("product__title", "user__username", "comment")
    list_editable = ("is_approved",)


@admin.register(ProductUpdate)
class ProductUpdateAdmin(admin.ModelAdmin):
    list_display = ("product", "version", "title", "released_at")
    search_fields = ("product__title", "version", "title")


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")
    search_fields = ("user__username", "product__title")


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "value", "used_count", "max_uses", "expires_at", "is_active")
    list_filter = ("discount_type", "is_active")
    search_fields = ("code",)
    list_editable = ("is_active",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_code", "user", "total_amount", "discount_amount", "cashback_awarded", "status", "gateway_name", "is_fulfilled", "created_at")
    list_filter = ("status", "gateway_name", "is_fulfilled", "created_at")
    search_fields = ("order_code", "tracking_code", "ref_id", "user__username")
    inlines = [OrderItemInline]


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_days", "price", "is_active")
    list_editable = ("is_active",)


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "start_date", "end_date", "is_active")
    list_filter = ("is_active", "plan")
    search_fields = ("user__username",)


class WalletTransactionInline(admin.TabularInline):
    model = WalletTransaction
    extra = 0
    readonly_fields = ("amount", "tx_type", "description", "reference", "created_at")


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("user", "balance", "updated_at")
    search_fields = ("user__username", "user__email")
    inlines = [WalletTransactionInline]


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ("wallet", "tx_type", "amount", "description", "reference", "created_at")
    list_filter = ("tx_type", "created_at")
    search_fields = ("wallet__user__username", "description", "reference")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "reading_time", "is_published", "created_at")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}


class CourseLessonInline(admin.TabularInline):
    model = CourseLesson
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "price", "is_vip_included", "is_published", "created_at")
    list_filter = ("level", "is_vip_included", "is_published")
    search_fields = ("title", "short_description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseLessonInline]
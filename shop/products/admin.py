from django.contrib import admin
from .models import Category, Brand, Product, ProductImage, ProductReview, Weight


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductReviewInline(admin.TabularInline):
    model = ProductReview
    extra = 0
    readonly_fields = ["user", "created_at"]


class WeightInline(
    admin.TabularInline
):  # or admin.StackedInline if you want bigger forms
    model = Weight
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "category",
        "brand",
        "price",
        "discount_price",
        "quantity",
        "is_active",
    ]
    list_filter = [
        "category",
        "brand",
        "is_new",
        "is_featured",
        "is_active",
        "created_at",
    ]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ["sold", "created_at", "updated_at"]

    inlines = [
        WeightInline,
        ProductImageInline,
        ProductReviewInline,
    ]  # ✅ added WeightInline here

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "title",
                    "slug",
                    "description",
                    "detail",
                    "category",
                    "brand",
                    "seller",
                )
            },
        ),
        ("Pricing", {"fields": ("price", "discount_price")}),
        ("Inventory", {"fields": ("quantity", "sold")}),
        ("Flags", {"fields": ("is_new", "is_featured", "is_active")}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )

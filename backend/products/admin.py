from django.contrib import admin
from .models import Product, Promotion


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "brand",
        "price",
        "stock",
    )


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "title",
        "discount_rate",
        "start_date",
        "end_date",
        "is_active",
    )

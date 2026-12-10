from django.contrib import admin
from .models import PurchaseHistory


@admin.register(PurchaseHistory)
class PurchaseHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "product",
        "quantity",
        "total_price",
        "purchased_at",
    )

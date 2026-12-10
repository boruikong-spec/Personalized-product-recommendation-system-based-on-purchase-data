from django.db import models
from users.models import User
from products.models import Product


class PurchaseHistory(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="회원"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="상품",
        related_name = "purchase_history"
    )

    quantity = models.PositiveIntegerField("수량", default=1)

    total_price = models.DecimalField(
        "총 금액",
        max_digits=10,
        decimal_places=2
    )

    purchased_at = models.DateTimeField(
        "구매시간",
        auto_now_add=True
    )

    class Meta:
        db_table = "purchase_history"
        verbose_name = "구매기록"
        verbose_name_plural = "구매기록"

    def __str__(self):
        return f"{self.user.name} - {self.product.name}"
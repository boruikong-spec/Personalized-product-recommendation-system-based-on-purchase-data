from django.db import models


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("drink", "음료"),
        ("snack", "간식"),
        ("instant", "즉석식품"),
        ("fruit", "과일"),
        ("daily", "생활용품"),
        ("other", "기타"),
    ]

    name = models.CharField("상품명", max_length=100)
    category = models.CharField("카테고리", max_length=20, choices=CATEGORY_CHOICES)
    brand = models.CharField("브랜드", max_length=50)

    price = models.DecimalField("가격", max_digits=10, decimal_places=2)
    stock = models.IntegerField("재고", default=0)

    taste_tag = models.CharField("맛 태그", max_length=50, blank=True)
    time_tag = models.CharField("시간 태그", max_length=50, blank=True)
    health_tag = models.CharField("건강 태그", max_length=50, blank=True)
    price_tag = models.CharField("가격 태그", max_length=50, blank=True)
    category_tag = models.CharField("카테고리 태그", max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "product"
        verbose_name = "상품"
        verbose_name_plural = "상품"

    def __str__(self):
        return self.name



class Promotion(models.Model):

    PROMOTION_TYPES = [
        ("discount", "할인"),
        ("one_plus_one", "1+1"),
        ("two_plus_one", "2+1"),
        ("member", "회원전용"),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="상품",
        related_name="promotions"
    )

    title = models.CharField(
        "프로모션명",
        max_length=100
    )

    promotion_type = models.CharField(
        "프로모션 유형",
        max_length=20,
        choices=PROMOTION_TYPES,
        default="discount"
    )

    discount_rate = models.FloatField(
        "할인율(%)",
        default=0
    )

    promotion_weight = models.FloatField(
        "추천 가중치",
        default=0.2
    )

    start_date = models.DateTimeField(
        "시작일"
    )

    end_date = models.DateTimeField(
        "종료일"
    )

    is_active = models.BooleanField(
        "활성화",
        default=True
    )

    class Meta:
        db_table = "promotion"
        verbose_name = "프로모션"
        verbose_name_plural = "프로모션"

    def __str__(self):
        return f"{self.product.name} - {self.title}"

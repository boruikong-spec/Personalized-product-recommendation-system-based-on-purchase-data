from django.db import models


class User(models.Model):

    GENDER_CHOICES = [
        ("male", "남성"),
        ("female", "여성"),
    ]

    phone = models.CharField(
        "전화번호",
        max_length=20,
        unique=True
    )

    name = models.CharField(
        "이름",
        max_length=50
    )

    gender = models.CharField(
        "성별",
        max_length=10,
        choices=GENDER_CHOICES
    )

    age = models.PositiveIntegerField(
        "나이"
    )

    created_at = models.DateTimeField(
        "가입일",
        auto_now_add=True
    )

    class Meta:
        db_table = "user"
        verbose_name = "회원"
        verbose_name_plural = "회원"

    def __str__(self):
        return self.name

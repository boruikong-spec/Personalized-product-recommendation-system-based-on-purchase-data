from django.db.models import Sum
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response

from products.models import Product, Promotion
from orders.models import PurchaseHistory

from .algorithm import (
    get_user_preferences,
    is_cold_start_user,
    get_product_recommendation,
    recommend_products,
)


def get_active_promotion_data(product):
    """
    当前有效促销(前端展示用)
    """
    now = timezone.now()

    promotion = Promotion.objects.filter(
        product=product,
        is_active=True,
        start_date__lte=now,
        end_date__gte=now
    ).first()

    if not promotion:
        return None

    return {
        "title": promotion.title,
        "discount_rate": promotion.discount_rate,
        "promotion_weight": promotion.promotion_weight,
    }


def get_user_purchase_count(product, user_id):
    """
    내 구매 횟수:当前用户对该商品的累计购买件数
    """
    return PurchaseHistory.objects.filter(
        user_id=user_id,
        product=product
    ).aggregate(
        total=Sum("quantity")
    )["total"] or 0


def build_product_data(item, user_id, extra=None):
    """
    把算法结果组装为 API 响应数据
    """

    product = item["product"]

    # 推荐度百分比:按该商品品类的可用满分归一,
    # 食品(1.50)和生活用品/기타(1.05)公平比较
    max_score = item["max_score"]

    recommendation_percent = max(
        0,
        min(
            round(item["score"] / max_score * 100),
            100
        )
    )

    data = {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "brand": product.brand,
        "price": product.price,

        # 내 구매 횟수 (当前用户)
        "purchase_count": get_user_purchase_count(
            product,
            user_id
        ),

        # 原始算法分数
        "score": item["score"],

        # 前端显示的推荐度
        "recommendation_percent": recommendation_percent,

        # 推荐理由
        "reason": " / ".join(item["reasons"]),

        "promotion": get_active_promotion_data(product),
    }

    if extra:
        data.update(extra)

    return data


class RecommendationAPIView(APIView):
    """
    首页 TOP 5 推荐
    """

    def get(self, request, user_id):

        recommendations = recommend_products(user_id)

        data = [
            build_product_data(item, user_id)
            for item in recommendations
        ]

        return Response(data)


class AllProductRecommendationAPIView(APIView):
    """
    商品购买页:所有有库存商品的推荐信息
    """

    def get(self, request, user_id):

        preferences = get_user_preferences(user_id)

        cold_start = is_cold_start_user(user_id)

        # TOP 5 商品 ID
        top5_ids = {
            item["product"].id
            for item in recommend_products(user_id)
        }

        products = Product.objects.filter(
            stock__gt=0
        )

        data = []

        for product in products:

            item = get_product_recommendation(
                product,
                preferences,
                cold_start
            )

            data.append(
                build_product_data(
                    item,
                    user_id,
                    extra={
                        "is_top5": product.id in top5_ids
                    }
                )
            )

        return Response(data)

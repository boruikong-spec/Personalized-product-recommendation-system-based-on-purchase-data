from django.urls import path

from .views import (
    RecommendationAPIView,
    AllProductRecommendationAPIView,
)


urlpatterns = [
    path(
        "all/<int:user_id>/",
        AllProductRecommendationAPIView.as_view(),
        name="recommend-all"
    ),

    path(
        "<int:user_id>/",
        RecommendationAPIView.as_view(),
        name="recommend"
    ),
]
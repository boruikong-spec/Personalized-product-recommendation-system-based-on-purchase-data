from django.urls import path

from .views import (
    PurchaseHistoryListCreateAPIView,
    PurchaseHistoryDetailAPIView,
)


urlpatterns = [
    path(
        "",
        PurchaseHistoryListCreateAPIView.as_view(),
        name="purchase-list"
    ),

    path(
        "<int:pk>/",
        PurchaseHistoryDetailAPIView.as_view(),
        name="purchase-detail"
    ),
]
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import PurchaseHistory
from .serializers import PurchaseHistorySerializer


class PurchaseHistoryListCreateAPIView(
    generics.ListCreateAPIView
):

    queryset = PurchaseHistory.objects.all()

    serializer_class = PurchaseHistorySerializer


class PurchaseHistoryDetailAPIView(APIView):

    def delete(self, request, pk):

        try:
            record = PurchaseHistory.objects.get(pk=pk)

        except PurchaseHistory.DoesNotExist:
            return Response(
                {
                    "detail": "구매 기록을 찾을 수 없습니다."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        user_id = request.query_params.get("user_id")

        # 防止删除其他用户的购买记录
        if str(record.user_id) != str(user_id):

            return Response(
                {
                    "detail": "삭제할 권한이 없습니다."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        record.delete()

        return Response(
            {
                "detail": "구매 기록이 삭제되었습니다."
            },
            status=status.HTTP_204_NO_CONTENT
        )
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import User


class LoginAPIView(APIView):

    def post(self, request):

        phone = request.data.get("phone")

        if not phone:
            return Response(
                {
                    "success": False,
                    "message": "휴대폰 번호를 입력해주세요."
                },
                status=400
            )

        try:
            user = User.objects.get(phone=phone)

        except User.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "등록되지 않은 사용자입니다."
                },
                status=404
            )

        return Response({
            "success": True,
            "message": "로그인 성공",
            "user": {
                "id": user.id,
                "phone": user.phone,
                "name": user.name,
                "gender": user.gender,
                "age": user.age
            }
        })


class RegisterAPIView(APIView):

    def post(self, request):

        phone = request.data.get("phone")
        name = request.data.get("name")
        gender = request.data.get("gender")
        age = request.data.get("age")

        # 전화번호 확인
        if not phone:
            return Response(
                {
                    "success": False,
                    "message": "휴대폰 번호를 입력해주세요."
                },
                status=400
            )

        # 이름 확인
        if not name:
            return Response(
                {
                    "success": False,
                    "message": "이름을 입력해주세요."
                },
                status=400
            )

        # 성별 확인
        if not gender:
            return Response(
                {
                    "success": False,
                    "message": "성별을 선택해주세요."
                },
                status=400
            )

        # 나이 확인
        if not age:
            return Response(
                {
                    "success": False,
                    "message": "나이를 입력해주세요."
                },
                status=400
            )

        # 이미 가입한 전화번호인지 확인
        if User.objects.filter(phone=phone).exists():
            return Response(
                {
                    "success": False,
                    "message": "이미 가입된 휴대폰 번호입니다."
                },
                status=400
            )

        # 회원 생성
        user = User.objects.create(
            phone=phone,
            name=name,
            gender=gender,
            age=age
        )

        return Response(
            {
                "success": True,
                "message": "회원가입 성공",
                "user": {
                    "id": user.id,
                    "phone": user.phone,
                    "name": user.name,
                    "gender": user.gender,
                    "age": user.age
                }
            },
            status=201
        )
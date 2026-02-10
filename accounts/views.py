from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        serializer = TokenObtainPairSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = serializer.validated_data

        access_cookie_name = getattr(settings, 'JWT_AUTH_COOKIE', 'access')
        refresh_cookie_name = getattr(settings, 'JWT_REFRESH_COOKIE', 'refresh')

        cookie_secure = getattr(settings, 'JWT_COOKIE_SECURE', False)
        cookie_samesite = getattr(settings, 'JWT_COOKIE_SAMESITE', 'Lax')

        response = Response(
            {
                'access': tokens.get('access'),
                'refresh': tokens.get('refresh'),
            },
            status=status.HTTP_200_OK,
        )

        response.set_cookie(
            access_cookie_name,
            tokens.get('access'),
            httponly=True,
            secure=cookie_secure,
            samesite=cookie_samesite,
        )
        response.set_cookie(
            refresh_cookie_name,
            tokens.get('refresh'),
            httponly=True,
            secure=cookie_secure,
            samesite=cookie_samesite,
        )

        return response

class RefreshView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        refresh_cookie_name = getattr(settings, 'JWT_REFRESH_COOKIE', 'refresh')
        refresh = request.COOKIES.get(refresh_cookie_name) or request.data.get('refresh')
        if not refresh:
            return Response({'detail': 'refresh is required'}, status=status.HTTP_400_BAD_REQUEST)

        token = RefreshToken(refresh)
        access = str(token.access_token)

        access_cookie_name = getattr(settings, 'JWT_AUTH_COOKIE', 'access')
        cookie_secure = getattr(settings, 'JWT_COOKIE_SECURE', False)
        cookie_samesite = getattr(settings, 'JWT_COOKIE_SAMESITE', 'Lax')

        response = Response({'access': access}, status=status.HTTP_200_OK)
        response.set_cookie(
            access_cookie_name,
            access,
            httponly=True,
            secure=cookie_secure,
            samesite=cookie_samesite,
        )
        return response

class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        refresh_cookie_name = getattr(settings, 'JWT_REFRESH_COOKIE', 'refresh')
        refresh = request.COOKIES.get(refresh_cookie_name) or request.data.get('refresh')
        if refresh:
            token = RefreshToken(refresh)
            token.blacklist()

        access_cookie_name = getattr(settings, 'JWT_AUTH_COOKIE', 'access')

        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(access_cookie_name)
        response.delete_cookie(refresh_cookie_name)
        return response

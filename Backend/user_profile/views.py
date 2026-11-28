import os
import logging
import requests
from urllib.parse import urlparse
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from drf_yasg.utils import swagger_auto_schema
from .models import UserProfile
from .serializers import (
    UserProfileSerializer, RegisterSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer
)

logger = logging.getLogger(__name__)
User = get_user_model()


class UserProfileViewSet(viewsets.ModelViewSet):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer


class PasswordResetRequestView(APIView):
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        user = User.objects.filter(email=email).first()

        if user:
            uid_value = urlsafe_base64_encode(force_bytes(user.pk))
            uid = uid_value.decode() if isinstance(uid_value, bytes) else uid_value
            token = default_token_generator.make_token(user)
            uid_for_url = uid.rstrip('=')
            reset_link = f"{os.getenv('FRONTEND_URL', 'http://localhost:5173')}/reset-password?uid={uid_for_url}&token={token}"

            try:
                resend_api_key = os.getenv('RESEND_API_KEY')
                resend_from_email = os.getenv('RESEND_FROM_EMAIL', 'onboarding@resend.dev')

                if resend_api_key:
                    resend_response = requests.post(
                        'https://api.resend.com/emails',
                        headers={
                            'Authorization': f'Bearer {resend_api_key}',
                            'Content-Type': 'application/json',
                        },
                        json={
                            'from': resend_from_email,
                            'to': [email],
                            'subject': 'Reset your password',
                            'text': f'Use this link to reset your password: {reset_link}',
                        },
                        timeout=10,
                    )
                    if not resend_response.ok:
                        logger.error(
                            'Password reset email provider failed: HTTP %s',
                            resend_response.status_code,
                        )
                        raise RuntimeError('Email provider rejected the request.')
                elif settings.DEBUG:
                    send_mail(
                        subject='Reset your password',
                        message=f'Use this link to reset your password: {reset_link}',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[email],
                        fail_silently=False,
                    )
                else:
                    logger.error('Password reset email rejected: RESEND_API_KEY is missing.')
                    raise RuntimeError('Email provider is not configured.')
            except Exception as exc:
                logger.error("Password reset email failed: %s", exc)
                return Response({
                    'error': 'Unable to send password reset email right now. Please try again later.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            'message': 'If an account with that email exists, a password reset link has been sent.'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    def post(self, request):
        data = request.data.copy()
        if 'uid' not in data and 'ui' in data:
            data['uid'] = data['ui']

        serializer = PasswordResetConfirmSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        uid = serializer.validated_data['uid']
        token = serializer.validated_data['token']
        password = serializer.validated_data['password']

        try:
            uid_with_padding = uid + '=' * (-len(uid) % 4)
            user_id = urlsafe_base64_decode(uid_with_padding).decode()
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({'error': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({'error': 'Invalid or expired reset token.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(password, user)
        except DjangoValidationError as e:
            return Response({'error': list(e.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(password)
        user.save()

        return Response({'message': 'Password reset successful.'}, status=status.HTTP_200_OK)
    
@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    
    @swagger_auto_schema(
        request_body=TokenObtainPairSerializer
    )

    def post(self, request):
        serializer = TokenObtainPairSerializer(data=request.data)

        if serializer.is_valid():
            refresh = serializer.validated_data['refresh']
            access = serializer.validated_data['access']

            response = Response({
                'access': access
            })

            is_production = not settings.DEBUG
            response.set_cookie(
                key='refresh_token',
                value=refresh,
                httponly=True,
                samesite='None' if is_production else 'Lax',
                path='/',
                secure=is_production,
            )

            return response

        return Response(
            serializer.errors,
            status=status.HTTP_401_UNAUTHORIZED
        )
        
class RefreshTokenView(APIView):

    def post(self, request):
        origin = request.META.get('HTTP_ORIGIN')
        if origin:
            origin_url = urlparse(origin)
            is_production = not settings.DEBUG
            frontend_url = urlparse(os.getenv('FRONTEND_URL', 'http://localhost:5173'))

            if is_production and (origin_url.scheme != 'https' or origin_url.netloc != frontend_url.netloc):
                return Response(
                    {"error": "Invalid origin."},
                    status=status.HTTP_403_FORBIDDEN
                )

        refresh = request.COOKIES.get("refresh_token")

        if not refresh:
            return Response(
                {"error": "Refresh token not found."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            refresh_token = RefreshToken(refresh)
            access = str(refresh_token.access_token)

            refresh_token.blacklist()
            refresh_token.set_jti()
            refresh_token.set_exp()
            refresh_token.set_iat()
            refresh_token.outstand()
            new_refresh = str(refresh_token)

            response = Response({"access": access})
            is_production = not settings.DEBUG
            response.set_cookie(
                key='refresh_token',
                value=new_refresh,
                httponly=True,
                samesite='None' if is_production else 'Lax',
                path='/',
                secure=is_production,
            )
            return response

        except TokenError:
            return Response(
                {"error": "Refresh token is invalid or expired."},
                status=status.HTTP_401_UNAUTHORIZED
            )

class LogoutView(APIView):
    def post(self, request):
        origin = request.META.get('HTTP_ORIGIN')
        if origin:
            origin_url = urlparse(origin)
            is_production = not settings.DEBUG
            frontend_url = urlparse(os.getenv('FRONTEND_URL', 'http://localhost:5173'))

            if is_production and (origin_url.scheme != 'https' or origin_url.netloc != frontend_url.netloc):
                return Response(
                    {"error": "Invalid origin."},
                    status=status.HTTP_403_FORBIDDEN
                )

        refresh = request.COOKIES.get("refresh_token")
        if refresh:
            try:
                token = RefreshToken(refresh)
                token.blacklist()
            except TokenError:
                pass
        response = Response({"message": "Logged out successfully."})
        is_production = not settings.DEBUG
        response.delete_cookie("refresh_token", samesite="None" if is_production else "Lax", path="/")
        return response
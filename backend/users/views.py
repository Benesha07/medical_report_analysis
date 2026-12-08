import secrets

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import EmailVerificationToken, PasswordResetToken
from .serializers import (
    RegisterSerializer, UserProfileSerializer, ChangePasswordSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer,
)

User = get_user_model()


def _tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


class RegisterView(generics.CreateAPIView):
    """Creates the account and fires an (async-able) email verification token."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token = secrets.token_urlsafe(32)
        EmailVerificationToken.objects.create(user=user, token=token)
        _send_verification_email(user, token)

        tokens = _tokens_for_user(user)
        return Response(
            {"user": UserProfileSerializer(user).data, **tokens},
            status=status.HTTP_201_CREATED,
        )


def _send_verification_email(user, token):
    # In production this should be queued (Celery) rather than sent inline.
    try:
        send_mail(
            subject="Verify your Medical Report Summarizer account",
            message=f"Hi {user.username}, use this code to verify your email: {token}",
            from_email=None,
            recipient_list=[user.email],
            fail_silently=True,
        )
    except Exception:
        pass


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token_value = request.data.get("token")
        record = EmailVerificationToken.objects.filter(token=token_value, used=False).first()
        if not record:
            return Response({"detail": "Invalid or expired token."}, status=400)
        record.used = True
        record.save(update_fields=["used"])
        record.user.is_email_verified = True
        record.user.save(update_fields=["is_email_verified"])
        return Response({"detail": "Email verified successfully."})


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"detail": "Old password is incorrect."}, status=400)
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        return Response({"detail": "Password changed successfully."})


class ForgotPasswordView(APIView):
    """Always returns 200 (even for unknown emails) to avoid user enumeration."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"]).first()
        if user:
            token = secrets.token_urlsafe(32)
            PasswordResetToken.objects.create(user=user, token=token)
            try:
                send_mail(
                    subject="Reset your password",
                    message=f"Use this token to reset your password: {token} (valid 1 hour)",
                    from_email=None,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
            except Exception:
                pass
        return Response({"detail": "If that email exists, a reset link has been sent."})


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = PasswordResetToken.objects.filter(
            token=serializer.validated_data["token"], used=False
        ).first()
        if not record or not record.is_valid():
            return Response({"detail": "Invalid or expired token."}, status=400)
        user = record.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        record.used = True
        record.save(update_fields=["used"])
        return Response({"detail": "Password reset successfully."})

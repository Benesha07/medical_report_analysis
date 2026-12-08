from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmailVerificationToken, PasswordResetToken


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_email_verified", "is_active", "created_at")
    list_filter = ("role", "is_email_verified", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Profile", {"fields": ("role", "phone_number", "is_email_verified", "preferred_language", "dark_mode")}),
    )


admin.site.register(EmailVerificationToken)
admin.site.register(PasswordResetToken)

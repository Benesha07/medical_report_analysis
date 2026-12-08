from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """Audit trail — also powers the admin 'Monitor OCR accuracy / AI usage' views."""

    class Action(models.TextChoices):
        LOGIN = "login", "Login"
        UPLOAD = "upload", "Upload"
        OCR_RUN = "ocr_run", "OCR Run"
        AI_EXPLAIN = "ai_explain", "AI Explanation"
        CHAT = "chat", "Chat"
        DOWNLOAD = "download", "Download"
        ADMIN_ACTION = "admin_action", "Admin Action"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="activity_logs")
    action = models.CharField(max_length=20, choices=Action.choices)
    detail = models.CharField(max_length=255, blank=True)
    success = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} by {self.user} @ {self.created_at:%Y-%m-%d %H:%M}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=150)
    message = models.CharField(max_length=500)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

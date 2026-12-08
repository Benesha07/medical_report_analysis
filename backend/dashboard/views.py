from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from reports.models import ExtractedTest, MedicalReport
from reports.serializers import MedicalReportListSerializer
from .models import ActivityLog, Notification
from .serializers import NotificationSerializer

User = get_user_model()


class DashboardStatsView(APIView):
    """
    Backs the user Dashboard: report count, latest reports, recent
    summaries, and a rollup of flagged (high/low) findings as 'health trends'.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        reports = MedicalReport.objects.filter(user=user)
        latest = reports.order_by("-uploaded_at")[:5]

        flagged = (
            ExtractedTest.objects.filter(report__user=user)
            .exclude(range_status="normal")
            .values("test_name", "range_status")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )

        return Response({
            "total_reports": reports.count(),
            "processed_reports": reports.filter(status=MedicalReport.Status.PROCESSED).count(),
            "processing_reports": reports.filter(status=MedicalReport.Status.PROCESSING).count(),
            "failed_reports": reports.filter(status=MedicalReport.Status.FAILED).count(),
            "latest_reports": MedicalReportListSerializer(latest, many=True).data,
            "flagged_findings": list(flagged),
        })


class AdminAnalyticsView(APIView):
    """Admin-only: user counts, OCR/AI activity, monitoring."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not getattr(request.user, "is_admin", False):
            return Response({"detail": "Admin access required."}, status=403)

        return Response({
            "total_users": User.objects.count(),
            "total_reports": MedicalReport.objects.count(),
            "reports_by_status": list(
                MedicalReport.objects.values("status").annotate(count=Count("id"))
            ),
            "ocr_runs": ActivityLog.objects.filter(action=ActivityLog.Action.OCR_RUN).count(),
            "ocr_failures": ActivityLog.objects.filter(action=ActivityLog.Action.OCR_RUN, success=False).count(),
            "ai_explanations_generated": ActivityLog.objects.filter(action=ActivityLog.Action.AI_EXPLAIN).count(),
            "recent_activity": list(
                ActivityLog.objects.order_by("-created_at")[:20].values(
                    "action", "detail", "success", "created_at", "user__username"
                )
            ),
        })


class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = Notification.objects.filter(user=request.user)
        return Response(NotificationSerializer(qs, many=True).data)

    def patch(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"detail": "All notifications marked read."})

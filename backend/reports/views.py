from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import pdf_export
from .models import ExtractedTest, MedicalReport
from .pipeline import process_report
from .serializers import (
    MedicalReportDetailSerializer, MedicalReportListSerializer,
    MedicalReportUploadSerializer,
)


class UploadReportView(generics.CreateAPIView):
    """
    Handles drag-and-drop upload and synchronously runs the full
    OCR -> extraction -> AI explanation -> summary pipeline.
    (Swap the direct `process_report` call for a Celery task to make this
    async and return immediately with status=uploaded/processing.)
    """
    serializer_class = MedicalReportUploadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = serializer.save()

        try:
            process_report(report)
        except Exception:
            # report.status is already set to 'failed' inside process_report;
            # still return 201 so the frontend can show the failure state.
            pass

        report.refresh_from_db()
        return Response(
            MedicalReportDetailSerializer(report).data,
            status=status.HTTP_201_CREATED,
        )


class ReportListView(generics.ListAPIView):
    """Supports ?search=&hospital=&test=&date_from=&date_to= for the Search feature."""
    serializer_class = MedicalReportListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = MedicalReport.objects.filter(user=self.request.user)
        params = self.request.query_params

        if search := params.get("search"):
            qs = qs.filter(report_name__icontains=search)
        if hospital := params.get("hospital"):
            qs = qs.filter(hospital_name__icontains=hospital)
        if date_from := params.get("date_from"):
            qs = qs.filter(report_date__gte=date_from)
        if date_to := params.get("date_to"):
            qs = qs.filter(report_date__lte=date_to)
        if test := params.get("test"):
            qs = qs.filter(extracted_tests__test_name__icontains=test).distinct()

        return qs


class ReportDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = MedicalReportDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return MedicalReport.objects.filter(user=self.request.user)


class HealthTrendsView(APIView):
    """Time series per test name for the dashboard charts."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        test_name = request.query_params.get("test_name")
        qs = ExtractedTest.objects.filter(report__user=request.user).select_related("report")
        if test_name:
            qs = qs.filter(test_name__iexact=test_name)
        qs = qs.order_by("report__report_date", "report__uploaded_at")

        series = {}
        for t in qs:
            series.setdefault(t.test_name, []).append({
                "date": (t.report.report_date or t.report.uploaded_at.date()).isoformat(),
                "value": t.numeric_value,
                "status": t.range_status,
                "report_id": t.report_id,
            })
        return Response(series)


class DownloadSummaryPDFView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        report = get_object_or_404(MedicalReport, pk=pk, user=request.user)
        pdf_bytes = pdf_export.build_summary_pdf(report)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="summary_{report.id}.pdf"'
        return response


class DownloadFullReportPDFView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        report = get_object_or_404(MedicalReport, pk=pk, user=request.user)
        pdf_bytes = pdf_export.build_full_report_pdf(report)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="full_report_{report.id}.pdf"'
        return response


class DownloadTextSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        report = get_object_or_404(MedicalReport, pk=pk, user=request.user)
        text = report.summary.overall_summary_text if hasattr(report, "summary") else "No summary available."
        response = HttpResponse(text, content_type="text/plain")
        response["Content-Disposition"] = f'attachment; filename="summary_{report.id}.txt"'
        return response

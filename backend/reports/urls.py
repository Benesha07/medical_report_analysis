from django.urls import path
from . import views

urlpatterns = [
    path("upload/", views.UploadReportView.as_view(), name="upload_report"),
    path("", views.ReportListView.as_view(), name="report_list"),
    path("<int:pk>/", views.ReportDetailView.as_view(), name="report_detail"),
    path("trends/", views.HealthTrendsView.as_view(), name="health_trends"),
    path("<int:pk>/download/summary-pdf/", views.DownloadSummaryPDFView.as_view(), name="download_summary_pdf"),
    path("<int:pk>/download/full-pdf/", views.DownloadFullReportPDFView.as_view(), name="download_full_pdf"),
    path("<int:pk>/download/summary-text/", views.DownloadTextSummaryView.as_view(), name="download_summary_text"),
]

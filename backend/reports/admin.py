from django.contrib import admin
from .models import MedicalReport, ExtractedTest, Summary


class ExtractedTestInline(admin.TabularInline):
    model = ExtractedTest
    extra = 0
    readonly_fields = ("test_name", "value", "unit", "reference_range", "range_status")


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ("id", "report_name", "user", "status", "hospital_name", "uploaded_at")
    list_filter = ("status", "hospital_name")
    search_fields = ("report_name", "original_filename", "user__username", "hospital_name")
    inlines = [ExtractedTestInline]


@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ("report", "created_at")

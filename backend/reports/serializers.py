import os

from django.conf import settings
from rest_framework import serializers

from .models import ExtractedTest, MedicalReport, Summary


class ExtractedTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedTest
        fields = [
            "id", "test_name", "value", "numeric_value", "unit",
            "reference_range", "range_status", "ai_explanation",
        ]


class SummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Summary
        fields = ["overall_summary_text", "key_findings", "recommendation", "disclaimer", "created_at"]


class MedicalReportListSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalReport
        fields = [
            "id", "report_name", "original_filename", "hospital_name",
            "report_date", "status", "uploaded_at", "processed_at",
        ]


class MedicalReportDetailSerializer(serializers.ModelSerializer):
    extracted_tests = ExtractedTestSerializer(many=True, read_only=True)
    summary = SummarySerializer(read_only=True)

    class Meta:
        model = MedicalReport
        fields = [
            "id", "report_name", "original_filename", "hospital_name",
            "report_date", "status", "error_message", "uploaded_at",
            "processed_at", "extracted_tests", "summary",
        ]


class MedicalReportUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalReport
        fields = ["id", "file", "report_name", "hospital_name", "report_date"]

    def validate_file(self, value):
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported file type '{ext}'. Allowed: {settings.ALLOWED_UPLOAD_EXTENSIONS}"
            )
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if value.size > max_bytes:
            raise serializers.ValidationError(f"File too large. Max size is {settings.MAX_UPLOAD_SIZE_MB}MB.")
        return value

    def create(self, validated_data):
        validated_data["original_filename"] = validated_data["file"].name
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)

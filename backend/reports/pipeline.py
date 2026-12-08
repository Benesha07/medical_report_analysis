"""
Orchestrates the full AI workflow described in the spec:
Upload -> OCR -> Extract Text -> Extract Medical Tests -> Compare with
Reference Values -> Generate AI Explanation -> Generate Overall Summary ->
Store in Database.

Runs synchronously for simplicity in this MVP. For production scale this
should be moved behind a task queue (Celery + Redis) triggered from the
upload view, with `status` polled by the frontend.
"""
import logging
import os
import re

from django.utils import timezone

from . import ai_engine, extraction, ocr
from .models import ExtractedTest, MedicalReport, Summary

logger = logging.getLogger(__name__)


def _parse_range_bounds(reference_range: str, knowledge):
    """Prefer the report's own reference range (matches the report's units), falling back to KB."""
    if reference_range:
        m = re.match(r"^\s*(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)\s*$", reference_range)
        if m:
            return float(m.group(1)), float(m.group(2))
    if knowledge:
        return knowledge.normal_range_low, knowledge.normal_range_high
    return None, None


def process_report(report: MedicalReport):
    report.status = MedicalReport.Status.PROCESSING
    report.save(update_fields=["status"])

    try:
        extension = os.path.splitext(report.file.name)[1]
        raw_text = ocr.extract_text(report.file.path, extension)
        report.raw_extracted_text = raw_text
        report.save(update_fields=["raw_extracted_text"])

        fields = extraction.extract_tests_from_text(raw_text)
        report.extracted_tests.all().delete()

        extracted_objs = []
        for field in fields:
            knowledge = None
            if field.knowledge_id:
                from knowledge_base.models import MedicalKnowledge
                knowledge = MedicalKnowledge.objects.filter(id=field.knowledge_id).first()

            low, high = _parse_range_bounds(field.reference_range, knowledge)
            status = ai_engine.classify_status(field.numeric_value, low, high)

            explanation = ai_engine.explain_test_result(
                field.test_name, field.value, field.unit, status, knowledge
            )

            obj = ExtractedTest.objects.create(
                report=report,
                knowledge=knowledge,
                test_name=field.test_name,
                value=field.value,
                numeric_value=field.numeric_value,
                unit=field.unit,
                reference_range=field.reference_range,
                range_status=status,
                ai_explanation=explanation,
            )
            extracted_objs.append(obj)

        summary_data = ai_engine.generate_overall_summary(extracted_objs)
        Summary.objects.update_or_create(
            report=report,
            defaults={
                "overall_summary_text": summary_data["summary_text"],
                "key_findings": summary_data["key_findings"],
                "recommendation": summary_data["recommendation"],
            },
        )

        report.status = MedicalReport.Status.PROCESSED
        report.processed_at = timezone.now()
        report.save(update_fields=["status", "processed_at"])

    except Exception as exc:
        logger.exception("Report processing failed for report #%s", report.id)
        report.status = MedicalReport.Status.FAILED
        report.error_message = str(exc)
        report.save(update_fields=["status", "error_message"])
        raise

    return report

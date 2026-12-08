from django.db import models


class MedicalKnowledge(models.Model):
    """
    One row per lab test. This is the reference engine that the extraction
    and range-comparison logic in `reports` looks values up against.
    """

    test_name = models.CharField(max_length=100, unique=True)
    aliases = models.JSONField(
        default=list, blank=True,
        help_text="Alternate names/abbreviations seen in real reports, e.g. ['Hb', 'Haemoglobin']",
    )
    unit = models.CharField(max_length=30, blank=True)
    normal_range_low = models.FloatField(null=True, blank=True)
    normal_range_high = models.FloatField(null=True, blank=True)

    description = models.TextField(blank=True)
    why_it_matters = models.TextField(blank=True)
    high_meaning = models.TextField(blank=True)
    low_meaning = models.TextField(blank=True)
    simple_explanation = models.TextField(blank=True)

    category = models.CharField(max_length=60, blank=True, help_text="e.g. Blood, Kidney, Thyroid, Lipid")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["test_name"]

    def __str__(self):
        return self.test_name

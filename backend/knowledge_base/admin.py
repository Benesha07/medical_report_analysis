from django.contrib import admin
from .models import MedicalKnowledge


@admin.register(MedicalKnowledge)
class MedicalKnowledgeAdmin(admin.ModelAdmin):
    list_display = ("test_name", "category", "unit", "normal_range_low", "normal_range_high")
    search_fields = ("test_name", "category")
    list_filter = ("category",)

from rest_framework import serializers
from .models import MedicalKnowledge


class MedicalKnowledgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalKnowledge
        fields = "__all__"

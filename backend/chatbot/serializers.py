from rest_framework import serializers
from .models import ChatHistory


class ChatHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatHistory
        fields = ["id", "report", "question", "answer", "created_at"]
        read_only_fields = ["answer", "created_at"]

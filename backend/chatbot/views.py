from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from reports import ai_engine
from reports.models import MedicalReport
from .models import ChatHistory
from .serializers import ChatHistorySerializer


class ChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        question = request.data.get("question", "").strip()
        report_id = request.data.get("report_id")
        if not question:
            return Response({"detail": "question is required."}, status=400)

        context = ""
        report = None
        if report_id:
            report = MedicalReport.objects.filter(id=report_id, user=request.user).first()
            if report:
                lines = [f"{t.test_name}: {t.value} {t.unit} ({t.range_status})" for t in report.extracted_tests.all()]
                context = "\n".join(lines)

        answer = ai_engine.answer_chat_question(question, context=context)

        chat = ChatHistory.objects.create(
            user=request.user, report=report, question=question, answer=answer
        )
        return Response(ChatHistorySerializer(chat).data, status=201)


class ChatHistoryListView(generics.ListAPIView):
    serializer_class = ChatHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = ChatHistory.objects.filter(user=self.request.user)
        if report_id := self.request.query_params.get("report_id"):
            qs = qs.filter(report_id=report_id)
        return qs

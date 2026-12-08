"""
AI explanation layer.

Every function here tries the OpenAI API first (if OPENAI_API_KEY is set)
and falls back to a deterministic, template-based explanation if the key is
missing or the API call fails. This means the product works out of the box
with zero external dependencies, and gets richer/more natural explanations
automatically once a key is configured — callers never need to know which
path was used.
"""
import logging

from django.conf import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a friendly medical-report explainer for patients with no medical "
    "background. Rules you must always follow: use simple, non-technical, "
    "reassuring language; never state a diagnosis; never use alarming words "
    "like 'dangerous' or 'severe' unless the value is critically abnormal; "
    "always end by encouraging the reader to consult a qualified healthcare "
    "professional; keep responses short (2-4 sentences unless asked for more)."
)


def _get_openai_client():
    if not settings.OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
        kwargs = {"api_key": settings.OPENAI_API_KEY}
        if settings.OPENAI_BASE_URL:
            kwargs["base_url"] = settings.OPENAI_BASE_URL
        return OpenAI(**kwargs)
    except Exception:
        logger.exception("Failed to initialize OpenAI client")
        return None


def classify_status(numeric_value, low, high) -> str:
    if numeric_value is None or low is None or high is None:
        return "unknown"
    if numeric_value < low:
        return "low"
    if numeric_value > high:
        return "high"
    return "normal"


def explain_test_result(test_name, value, unit, status, knowledge) -> str:
    """Generate a single-test explanation. `knowledge` is a MedicalKnowledge instance or None."""
    client = _get_openai_client()
    if client:
        try:
            context = ""
            if knowledge:
                context = (
                    f"Background on {test_name}: {knowledge.description} "
                    f"High meaning: {knowledge.high_meaning} Low meaning: {knowledge.low_meaning}"
                )
            prompt = (
                f"Test: {test_name}\nValue: {value} {unit}\nStatus: {status}\n{context}\n\n"
                "Write a short (2-3 sentence) patient-friendly explanation of this single result."
            )
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=200,
                temperature=0.4,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            logger.exception("OpenAI call failed for explain_test_result, using template fallback")

    return _template_test_explanation(test_name, status, knowledge)


def _template_test_explanation(test_name, status, knowledge) -> str:
    if status == "normal":
        return f"Your {test_name} level is within the normal range, which is a good sign."
    if status == "high":
        meaning = (knowledge.high_meaning if knowledge and knowledge.high_meaning
                   else "It's worth discussing this with your doctor.")
        return f"Your {test_name} level is above the normal range. {meaning}"
    if status == "low":
        meaning = (knowledge.low_meaning if knowledge and knowledge.low_meaning
                   else "It's worth discussing this with your doctor.")
        return f"Your {test_name} level is below the normal range. {meaning}"
    return f"We couldn't automatically compare your {test_name} result to a standard range. Please check with your doctor."


def generate_overall_summary(extracted_tests) -> dict:
    """
    extracted_tests: iterable of ExtractedTest model instances (already saved,
    with range_status set). Returns {"summary_text", "key_findings", "recommendation"}.
    """
    findings = []
    for t in extracted_tests:
        if t.range_status in ("high", "low"):
            findings.append(f"{t.test_name} is {t.range_status} ({t.value} {t.unit})")

    client = _get_openai_client()
    if client:
        try:
            lines = "\n".join(
                f"- {t.test_name}: {t.value} {t.unit} ({t.range_status})" for t in extracted_tests
            )
            prompt = (
                f"Here are a patient's lab results:\n{lines}\n\n"
                "Write:\n1) A short bulleted overall summary of what stands out (3-5 bullets max)\n"
                "2) One-sentence overall recommendation.\n"
                "Keep it simple, non-alarming, and never diagnose."
            )
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=350,
                temperature=0.4,
            )
            text = response.choices[0].message.content.strip()
            return {
                "summary_text": text,
                "key_findings": findings,
                "recommendation": "Please consult your healthcare provider to review these results.",
            }
        except Exception:
            logger.exception("OpenAI call failed for generate_overall_summary, using template fallback")

    return _template_overall_summary(extracted_tests, findings)


def _template_overall_summary(extracted_tests, findings) -> dict:
    if not findings:
        summary_text = "Your report indicates:\n\n• All measured values appear to be within their normal ranges."
    else:
        bullet_lines = "\n".join(f"• {f}" for f in findings)
        summary_text = f"Your report indicates:\n\n{bullet_lines}"
    return {
        "summary_text": summary_text,
        "key_findings": findings,
        "recommendation": "Please consult your healthcare provider to review these results and discuss next steps.",
    }


MEDICAL_KEYWORDS = (
    "hemoglobin", "rbc", "wbc", "platelet", "cholesterol", "hdl", "ldl",
    "triglyceride", "sugar", "glucose", "hba1c", "creatinine", "urea",
    "ferritin", "vitamin", "calcium", "sodium", "potassium", "tsh", "t3", "t4",
    "test", "report", "result", "range", "normal", "high", "low", "level",
    "blood", "iron", "thyroid", "kidney", "liver", "diet", "food",
    "summary", "summarize", "abnormal", "flagged", "lab", "value",
    "health", "symptom", "doctor",
)


def is_medical_question(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in MEDICAL_KEYWORDS)


def answer_chat_question(question: str, context: str = "") -> str:
    if not is_medical_question(question):
        return (
            "I can only help with questions related to your medical report and lab "
            "test results — things like what a test means, or why a value might be "
            "high or low. Could you rephrase your question around your report?"
        )

    client = _get_openai_client()
    if client:
        try:
            prompt = f"Report context (may be empty):\n{context}\n\nPatient question: {question}"
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=250,
                temperature=0.4,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            logger.exception("OpenAI call failed for answer_chat_question, using template fallback")

    return _template_chat_answer(question, context=context)


def _template_chat_answer(question: str, context: str = "") -> str:
    from knowledge_base.models import MedicalKnowledge
    q = question.lower()
    context_lines = [line.strip() for line in context.splitlines() if line.strip()]

    for entry in MedicalKnowledge.objects.all():
        names = [entry.test_name.lower()] + [a.lower() for a in (entry.aliases or [])]
        if any(name in q for name in names):
            report_line = next(
                (line for line in context_lines if line.lower().startswith(f"{entry.test_name.lower()}:")),
                None,
            )
            parts = []
            if report_line:
                parts.append(f"In your report, {report_line}.")
            parts.append(f"{entry.test_name}: {entry.simple_explanation or entry.description}")
            if report_line and "(high)" in report_line.lower() and entry.high_meaning:
                parts.append(entry.high_meaning)
            elif report_line and "(low)" in report_line.lower() and entry.low_meaning:
                parts.append(entry.low_meaning)
            parts.append(
                f"Normal range is typically {entry.normal_range_low}-{entry.normal_range_high} {entry.unit}. "
                "For guidance specific to your situation, please consult your doctor."
            )
            return " ".join(parts)

    if context_lines:
        flagged = [line for line in context_lines if "(high)" in line.lower() or "(low)" in line.lower()]
        if flagged:
            bullet_lines = "\n".join(f"• {line}" for line in flagged)
            return (
                f"Here are the out-of-range results in your report:\n\n{bullet_lines}\n\n"
                "You can ask me about any specific test name (for example, Hemoglobin, TSH, or Cholesterol), "
                "and please consult your doctor to review these results."
            )
        return (
            "All extracted values in this report are within their reference ranges. "
            "Ask about any specific test name if you'd like to know what it measures, "
            "and consult your doctor with any questions."
        )

    return (
        "I don't have specific information on that yet. In general, please discuss "
        "your specific results and any symptoms with a qualified healthcare professional."
    )

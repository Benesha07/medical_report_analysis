"""
Turns raw report text into structured {test_name, value, unit, reference_range}
records by matching against the MedicalKnowledge base (test_name + aliases),
then pulling the nearest numeric value and an optional embedded reference range.

This is intentionally a transparent, debuggable rule-based pass rather than an
opaque LLM call — extraction accuracy matters most here, and regex + a known
test vocabulary is far more reliable and auditable than free-form generation.
"""
import re
from dataclasses import dataclass
from typing import Optional

from knowledge_base.models import MedicalKnowledge

# Matches a number (int/decimal, optionally negative) e.g. 9.8, 185, 0.6
NUMBER_RE = r"-?\d+(?:\.\d+)?"

# Matches an embedded reference range like "12-16", "12 - 16", "(12–16)"
RANGE_RE = re.compile(rf"({NUMBER_RE})\s*[-–to]{{1,4}}\s*({NUMBER_RE})")
UPPER_RANGE_RE = re.compile(rf"(?:<=|<)\s*({NUMBER_RE})")

# Matches "<value> <optional unit>" including scientific notation units like "X 10^6/µL" or "X 10³ / µL"
SCIENTIFIC_UNIT_RE = r"(?:[xX×]\s*10\s*(?:\^\s*\d+|[³⁶])(?:\s*/\s*[µu]?[Ll])?)"
PLAIN_UNIT_RE = r"(?:[a-zA-Z%µ³²]+(?:\s*/\s*[a-zA-Z%µ³²]+)*)"
VALUE_RE = re.compile(
    rf"(?<![A-Za-z0-9./:-])({NUMBER_RE})(?![A-Za-z0-9:-])(?:\s+({SCIENTIFIC_UNIT_RE}|{PLAIN_UNIT_RE})|\s*(%))?"
)

# Metadata, header, footer, and prose lines that must never be parsed as test results
NON_RESULT_PREFIXES = (
    "name :", "name:", "patient name", "referred by", "address :", "address:",
    "sample collected", "sample received", "report released", "sample type",
    "barcode", "labcode", "processed at", "tests done", "test asked",
    "report status", "report remarks", "clinical significance", "specifications",
    "kit validation", "method :", "method:", "method:-", "disclaimer",
    "remarks :", "note :", "note:", "alert", "page :", "reference :",
    "references :", "conditions of reporting", "explanations", "suggestions",
    "desirable ", "borderline ", "deficiency :", "insufficiency :",
    "sufficiency :", "toxicity :", "bio. ref. interval", "test name ",
    "observed value", "*note",
)

NON_RESULT_SUBSTRINGS = (
    "patient name", "referred by", "sample collected", "sample received",
    "report released", "barcode :", "labcode:", "tests done :", "test asked :",
    "report status :", "report availability", "kit validation",
    "reference ranges as per",
)

INVALID_UNITS = {"y/f", "y/m", "part", "combo", "ready", "of", "days"}


@dataclass
class ExtractedField:
    test_name: str
    value: str
    numeric_value: Optional[float]
    unit: str
    reference_range: str
    knowledge_id: Optional[int]


def _compile_alias_pattern(alias: str) -> re.Pattern:
    escaped = re.escape(alias.strip()).replace(r"\ ", r"[\s-]+").replace(r"\-", r"[\s-]+")
    escaped = re.sub(r"([A-Za-z])(\d+)", r"\1-?\2", escaped)
    return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)


def _build_alias_index():
    """Maps every alias/name -> (pattern, MedicalKnowledge row), longest names first
    so 'Total Cholesterol' matches before 'Cholesterol' and '25-OH Vitamin D' before 'Vitamin D'."""
    index = []
    for entry in MedicalKnowledge.objects.all():
        names = [entry.test_name] + (entry.aliases or [])
        for name in names:
            clean = name.strip()
            if clean:
                index.append((len(clean), _compile_alias_pattern(clean), entry))
    index.sort(key=lambda item: item[0], reverse=True)
    return [(pattern, entry) for _, pattern, entry in index]


def _is_non_result_line(line: str) -> bool:
    low = line.strip().lower()
    if not low:
        return True
    if low.endswith(" ready") or low.endswith(" processing") or "cancelled in lab" in low:
        return True
    if low.startswith(("•", "v ", "*")):
        return True
    if any(low.startswith(p) for p in NON_RESULT_PREFIXES):
        return True
    if any(s in low for s in NON_RESULT_SUBSTRINGS):
        return True
    # Long narrative sentences are clinical explanations, not result rows
    if len(low) > 140 and ". " in low:
        return True
    return False


def _is_excluded_context(line: str, match_start: int, value_abs_start: int, test_name: str, matched_text: str) -> bool:
    prefix = line[:value_abs_start].lower()
    before_match = line[:match_start].lower()

    # Ratio / composite lines (e.g. "LDL / HDL RATIO 1.4", "TC/ HDL CHOLESTEROL RATIO 2.5")
    if "ratio" in prefix:
        return True

    if test_name == "Hemoglobin":
        if any(w in prefix for w in ("corpuscular", "mch", "mchc", "glycated", "hba1c", "a1c")):
            return True

    if test_name == "HDL":
        if before_match.rstrip().endswith(("non-", "non", "/")):
            return True

    if test_name == "LDL":
        if before_match.rstrip().endswith(("v", "/")):
            return True

    if test_name == "Cholesterol" and "total" not in matched_text.lower():
        if any(w in prefix for w in ("hdl", "ldl", "vldl", "non-hdl")):
            return True

    if test_name in ("T3", "T4") and "free" in before_match[-10:]:
        return True

    return False


def _clean_unit(raw_unit: str, fallback_unit: str) -> str:
    unit = (raw_unit or "").strip()
    if not unit:
        return fallback_unit
    # Normalize "X 10^6/µL" or "X 10³ / µL" -> "10^6/µL" / "10³/µL"
    unit = re.sub(r"^[xX×]\s*", "", unit)
    unit = re.sub(r"\s*/\s*", "/", unit)
    return unit or fallback_unit


def _extract_from_text_segment(segment: str, alias_index, seen_tests: set) -> list[ExtractedField]:
    results = []
    for pattern, knowledge in alias_index:
        if knowledge.test_name in seen_tests:
            continue
        match = pattern.search(segment)
        if not match:
            continue

        remainder = segment[match.end():match.end() + 70]
        value_match = VALUE_RE.search(remainder)
        if not value_match:
            continue

        numeric_str = value_match.group(1)
        raw_unit = value_match.group(2) or value_match.group(3) or ""
        if raw_unit.strip().lower() in INVALID_UNITS:
            continue

        value_abs_start = match.end() + value_match.start()
        if _is_excluded_context(segment, match.start(), value_abs_start, knowledge.test_name, match.group(0)):
            continue

        try:
            numeric_value = float(numeric_str)
        except ValueError:
            continue

        after_value = remainder[value_match.end():value_match.end() + 45]
        range_match = RANGE_RE.search(after_value)
        upper_match = UPPER_RANGE_RE.search(after_value) if not range_match else None
        if range_match:
            reference_range = f"{range_match.group(1)}-{range_match.group(2)}"
        elif upper_match:
            reference_range = f"0-{upper_match.group(1)}"
        elif knowledge.normal_range_low is not None:
            reference_range = f"{knowledge.normal_range_low}-{knowledge.normal_range_high}"
        else:
            reference_range = ""

        results.append(ExtractedField(
            test_name=knowledge.test_name,
            value=numeric_str,
            numeric_value=numeric_value,
            unit=_clean_unit(raw_unit, knowledge.unit),
            reference_range=reference_range,
            knowledge_id=knowledge.id,
        ))
        seen_tests.add(knowledge.test_name)
    return results


def extract_tests_from_text(raw_text: str) -> list[ExtractedField]:
    if not raw_text or not raw_text.strip():
        return []

    alias_index = _build_alias_index()
    lines = [l.strip() for l in raw_text.replace("\r", "\n").split("\n") if l.strip()]

    seen_tests = set()
    results = []

    # Pass 1: single-line extraction (prevents header/address lines bleeding into test names)
    clean_lines = [l for l in lines if not _is_non_result_line(l)]
    for line in clean_lines:
        results.extend(_extract_from_text_segment(line, alias_index, seen_tests))

    # Pass 2: adjacent 2-line fallback for OCR reports where test name and value wrap onto next line
    for i in range(len(clean_lines) - 1):
        first, second = clean_lines[i], clean_lines[i + 1]
        if re.match(rf"^\s*{NUMBER_RE}\b", second) and not re.search(rf"{NUMBER_RE}\s*$", first):
            results.extend(_extract_from_text_segment(f"{first} {second}", alias_index, seen_tests))

    return results

from django.test import TestCase

from knowledge_base.models import MedicalKnowledge
from reports.extraction import extract_tests_from_text
from reports.pipeline import _parse_range_bounds


class ExtractionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        MedicalKnowledge.objects.bulk_create([
            MedicalKnowledge(test_name="Hemoglobin", aliases=["Hb", "Haemoglobin"], unit="g/dL", normal_range_low=12.0, normal_range_high=16.0),
            MedicalKnowledge(test_name="Sodium", aliases=["Serum Sodium", "Na"], unit="mEq/L", normal_range_low=135.0, normal_range_high=145.0),
            MedicalKnowledge(test_name="Potassium", aliases=["Serum Potassium", "K"], unit="mEq/L", normal_range_low=3.5, normal_range_high=5.1),
            MedicalKnowledge(test_name="TSH", aliases=["Thyroid Stimulating Hormone"], unit="µIU/mL", normal_range_low=0.4, normal_range_high=4.0),
            MedicalKnowledge(test_name="T4", aliases=["Thyroxine"], unit="µg/dL", normal_range_low=5.0, normal_range_high=12.0),
            MedicalKnowledge(test_name="Cholesterol", aliases=["Total Cholesterol"], unit="mg/dL", normal_range_low=0.0, normal_range_high=200.0),
            MedicalKnowledge(test_name="HDL", aliases=["HDL Cholesterol"], unit="mg/dL", normal_range_low=40.0, normal_range_high=60.0),
            MedicalKnowledge(test_name="LDL", aliases=["LDL Cholesterol"], unit="mg/dL", normal_range_low=0.0, normal_range_high=100.0),
            MedicalKnowledge(test_name="Vitamin B12", aliases=["B12"], unit="pg/mL", normal_range_low=200.0, normal_range_high=900.0),
            MedicalKnowledge(test_name="WBC", aliases=["Total Leucocyte Count"], unit="/µL", normal_range_low=4000.0, normal_range_high=11000.0),
            MedicalKnowledge(test_name="Platelets", aliases=["Platelet Count"], unit="/µL", normal_range_low=150000.0, normal_range_high=450000.0),
        ])

    def test_ignores_headers_ratios_and_barcodes(self):
        sample = "\n".join([
            "Patient Name : MS TEST (18Y/F)",
            "Address : (6291659025), ROAD",
            "SODIUM Ready",
            "HEMOGRAM - 6 PART (DIFF) Ready",
            "T3-T4-USTSH Ready",
            "VITAMIN D TOTAL AND B12 COMBO Ready",
            "Sample Type | Barcode : EDTA Whole Blood | FB121477",
            "KIDPRO Ready",
            "LDL / HDL RATIO 1.4 Ratio 1.5-3.5",
            "TC/ HDL CHOLESTEROL RATIO 2.5 Ratio 3 - 5",
            "NON-HDL CHOLESTEROL CALCULATED 83.5 mg/dL < 160",
            "VLDL CHOLESTEROL CALCULATED 10.28 mg/dL 5 - 40",
            "Mean Corpuscular Hemoglobin (MCH) 22.1 pg 27.0-32.0",
            "TOTAL CHOLESTEROL PHOTOMETRY 140 mg/dL < 200",
            "HDL CHOLESTEROL - DIRECT PHOTOMETRY 56 mg/dL 40-60",
            "LDL CHOLESTEROL - DIRECT PHOTOMETRY 79 mg/dL < 100",
            "SODIUM I.S.E - INDIRECT 140.82 mmol/L 136 - 145",
            "TOTAL THYROXINE (T4) C.M.I.A 7.2 µg/dL 4.87-11.72",
            "TSH - ULTRASENSITIVE C.M.I.A 3.877 µIU/mL 0.35-4.94",
            "VITAMIN B-12 E.C.L.I.A 386 pg/mL",
            "HEMOGLOBIN SLS-Hemoglobin Method 11.2 g/dL 12.0-15.0",
            "TOTAL LEUCOCYTE COUNT (WBC) HF & FC 6.23 X 10³ / µL 4.0 - 10.0",
            "PLATELET COUNT HF & EI 306 X 10³ / µL 150-410",
        ])
        by_name = {f.test_name: f for f in extract_tests_from_text(sample)}
        self.assertNotIn("Potassium", by_name)
        self.assertEqual(by_name["Sodium"].value, "140.82")
        self.assertEqual(by_name["Cholesterol"].value, "140")
        self.assertEqual(by_name["Cholesterol"].reference_range, "0-200")
        self.assertEqual(by_name["HDL"].value, "56")
        self.assertEqual(by_name["LDL"].value, "79")
        self.assertEqual(by_name["T4"].value, "7.2")
        self.assertEqual(by_name["TSH"].value, "3.877")
        self.assertEqual(by_name["Vitamin B12"].value, "386")
        self.assertEqual(by_name["Hemoglobin"].value, "11.2")
        self.assertEqual(by_name["WBC"].value, "6.23")
        self.assertEqual(by_name["WBC"].unit, "10³/µL")
        self.assertEqual(by_name["WBC"].reference_range, "4.0-10.0")
        self.assertEqual(_parse_range_bounds(by_name["WBC"].reference_range, None), (4.0, 10.0))
        self.assertEqual(by_name["Platelets"].value, "306")
        self.assertEqual(by_name["Platelets"].reference_range, "150-410")

    def test_two_line_ocr_fallback(self):
        sample = "Hemoglobin\n10.5 g/dL 12-16\nTSH\n2.1 µIU/mL 0.4-4.0"
        by_name = {f.test_name: f for f in extract_tests_from_text(sample)}
        self.assertEqual(by_name["Hemoglobin"].value, "10.5")
        self.assertEqual(by_name["TSH"].value, "2.1")

import unittest
from datetime import date
from types import SimpleNamespace

from app.services.experience_matcher import calculate_experience_fit
from app.services.job_requirement_extractor import extract_experience, extract_experience_requirements


class ExperienceExtractionTests(unittest.TestCase):
    def test_extracts_minimum_years(self):
        result = extract_experience_requirements("Minimum of 3 years of relevant experience is required.")
        self.assertEqual(result["minimum_years"], 3)
        self.assertIsNone(result["maximum_years"])
        self.assertEqual(extract_experience("3+ years of professional experience"), "3+ years")

    def test_extracts_experience_range(self):
        result = extract_experience_requirements("Candidates should have 2-4 years of work experience.")
        self.assertEqual(result["minimum_years"], 2)
        self.assertEqual(result["maximum_years"], 4)

    def test_dates_in_resume_experience_section(self):
        student = SimpleNamespace(resumes=[SimpleNamespace(extracted_text="Professional Experience\nEngineer | Acme\nJan 2022 - Dec 2023\n\nEducation\n2020 - 2024")])
        job = SimpleNamespace(job_description="Minimum 3 years of experience.", experience_required=None)
        result = calculate_experience_fit(student, job, as_of=date(2024, 1, 1))
        self.assertAlmostEqual(result["student_years"], 2.0, delta=0.1)
        self.assertEqual(result["evidence_source"], "resume")
        self.assertFalse(result["meets_minimum"])
        self.assertGreater(result["score"], 60)

    def test_internship_experience_is_weighted(self):
        student = SimpleNamespace(resumes=[SimpleNamespace(extracted_text="Work Experience\nSoftware Intern\n2022-01 to 2024-01")])
        job = SimpleNamespace(job_description="", experience_required=None)
        result = calculate_experience_fit(student, job, as_of=date(2024, 1, 1))
        self.assertAlmostEqual(result["student_years"], 1.0, delta=0.1)

    def test_no_evidence_is_unknown_not_zero(self):
        student = SimpleNamespace(resumes=[SimpleNamespace(extracted_text="Education\n2020 - 2024\nProjects\n2022 - 2023")])
        job = SimpleNamespace(job_description="At least 5 years of experience.", experience_required=None)
        result = calculate_experience_fit(student, job)
        self.assertEqual(result["score"], 50)
        self.assertIsNone(result["student_years"])
        self.assertIsNone(result["meets_minimum"])


if __name__ == "__main__":
    unittest.main()

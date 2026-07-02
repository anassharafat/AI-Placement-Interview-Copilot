import unittest
import sys
import os

# Add parent directory to path so we can import local modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.resume_exporter import convert_markdown_to_pdf, convert_markdown_to_docx
from agents.resume_agent import ResumeAgent

class TestResumeModule(unittest.TestCase):
    def setUp(self):
        self.sample_markdown = """# Demo Candidate
Email: candidate@placementcopilot.ai

## Professional Summary
An ambitious software engineer specializing in optimized algorithms and scalable systems.

## Technical Skills
* Core Languages: Python, JavaScript, Go
* Databases: PostgreSQL, Redis

## Experience
### Software Engineer Intern
- Engineered automated clean pipelines in Python, decreasing execution time by 40%.
- Refactored PostgreSQL database schemas, reducing query response metrics by 25%.

## Projects
### Distributed Task Scheduler
- Build a microservices-based chat app using WebSockets and Redis.
"""

    def test_pdf_conversion(self):
        """Verifies that markdown converts to a non-empty PDF bytes stream."""
        pdf_bytes = convert_markdown_to_pdf(self.sample_markdown)
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertTrue(len(pdf_bytes) > 0)
        # PDF files start with %PDF
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))

    def test_docx_conversion(self):
        """Verifies that markdown converts to a non-empty DOCX bytes stream."""
        docx_bytes = convert_markdown_to_docx(self.sample_markdown)
        self.assertIsInstance(docx_bytes, bytes)
        self.assertTrue(len(docx_bytes) > 0)
        # DOCX is a zip file, should start with PK zip signature PK\x03\x04
        self.assertTrue(docx_bytes.startswith(b"PK\x03\x04"))

    def test_resume_agent_fallback(self):
        """Verifies that ResumeAgent handles empty key with correct schema-compliant fallback response."""
        agent = ResumeAgent(api_key=None)
        analysis = agent.analyze("Wrote Python scripts", "Software Engineer job description")
        
        # Verify schema presence
        self.assertIn("ats_score", analysis)
        self.assertIn("skills_score", analysis)
        self.assertIn("resume_quality_score", analysis)
        self.assertIn("readability_score", analysis)
        self.assertIn("detected_sections", analysis)
        self.assertIn("missing_sections", analysis)
        self.assertIn("grammar_issues", analysis)
        self.assertIn("professional_language_suggestions", analysis)
        self.assertIn("bullet_point_improvements", analysis)
        self.assertIn("weak_lines_rewritten", analysis)
        self.assertIn("optimized_keywords", analysis)
        self.assertIn("missing_skills", analysis)
        self.assertIn("missing_keywords", analysis)
        self.assertIn("recommended_projects", analysis)
        self.assertIn("recommended_certifications", analysis)
        self.assertIn("recommended_technical_skills", analysis)
        self.assertIn("recommended_soft_skills", analysis)
        self.assertIn("suggested_template", analysis)
        self.assertIn("interview_questions", analysis)
        self.assertIn("cover_letter", analysis)
        self.assertIn("ats_friendly_resume_markdown", analysis)
        
        # Verify type compliance
        self.assertIsInstance(analysis["detected_sections"], dict)
        self.assertIsInstance(analysis["missing_sections"], list)
        self.assertIsInstance(analysis["bullet_point_improvements"], list)
        self.assertIsInstance(analysis["weak_lines_rewritten"], list)

if __name__ == "__main__":
    unittest.main()

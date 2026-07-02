import google.generativeai as genai
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("ResumeAgent")

class ResumeAgent:
    """Agent that analyzes the resume text to score structure, grammar, content, and suggest enhancements."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def analyze(self, resume_text: str, job_description: str = "") -> dict:
        """Analyzes a candidate's resume and extracts actionable tips.
        Compares with job description if provided.
        """
        if not resume_text or not resume_text.strip():
            return self._get_fallback_analysis()
            
        if not self.api_key:
            logger.warning("No Gemini API Key found. Emitting fallback analysis.")
            return self._get_fallback_analysis(resume_text, job_description)
            
        prompt = f"""
        You are a staff technical recruiter, resume writer, and career coach.
        Analyze this candidate's resume and compile a thorough diagnostic report in JSON.
        If a target job description is provided below, compare the resume against it, highlight missing skills/keywords, and draft a cover letter.
        
        Do not add any markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "ats_score": 85,
            "skills_score": 80,
            "resume_quality_score": 90,
            "readability_score": 85,
            "detected_sections": {{
                "Personal Information": "present",
                "Summary": "present",
                "Skills": "present",
                "Education": "present",
                "Experience": "present",
                "Projects": "present",
                "Certifications": "missing",
                "Achievements": "missing"
            }},
            "missing_sections": ["Certifications", "Achievements"],
            "grammar_issues": [
                "Found passive voice in Experience section: 'Responsible for writing code.' Consider using active verbs."
            ],
            "professional_language_suggestions": [
                "Improve professional language: change 'helped make the site' to 'Architected responsive frontend components'."
            ],
            "bullet_point_improvements": [
                {{
                    "original": "Worked on database tables.",
                    "improved": "Refactored PostgreSQL database schemas, reducing query response metrics by 25%."
                }}
            ],
            "weak_lines_rewritten": [
                {{
                    "original": "Wrote some scripts to fetch data.",
                    "improved": "Automated data harvesting pipelines in Python, saving 5 hours of manual team work weekly."
                }}
            ],
            "optimized_keywords": ["FastAPI", "Docker", "Kubernetes", "CI/CD"],
            "missing_skills": ["AWS", "Terraform"],
            "missing_keywords": ["infrastructure as code", "scalable systems"],
            "recommended_projects": [
                "Build a microservices-based chat app using WebSockets and Redis."
            ],
            "recommended_certifications": [
                "AWS Certified Solutions Architect"
            ],
            "recommended_technical_skills": ["Go", "Kubernetes"],
            "recommended_soft_skills": ["Stakeholder communication", "Agile leadership"],
            "suggested_template": "Modern Minimalist: Highlight experience and skills clearly without distracting visuals.",
            "interview_questions": [
                "How would you optimize query performance for a slow-running PostgreSQL database?"
            ],
            "cover_letter": "Dear Hiring Manager,\\n\\nI am excited to apply for the position...",
            "ats_friendly_resume_markdown": "# CANDIDATE NAME\\n\\n## Professional Summary\\n... (formatted clean ATS-friendly markdown resume)"
        }}

        Ensure all values are filled in realistically and comprehensively.
        
        Candidate Resume:
        {resume_text}
        
        Target Job Description (Optional):
        {job_description}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            # Remove any raw ```json prefix if the model returns it
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            
            data = safe_json_loads(text)
            
            # Ensure required keys exist
            required_keys = [
                "ats_score", "skills_score", "resume_quality_score", "readability_score", 
                "detected_sections", "missing_sections", "grammar_issues", 
                "professional_language_suggestions", "bullet_point_improvements", 
                "weak_lines_rewritten", "optimized_keywords", "missing_skills", 
                "missing_keywords", "recommended_projects", "recommended_certifications", 
                "recommended_technical_skills", "recommended_soft_skills", "suggested_template", 
                "interview_questions", "cover_letter", "ats_friendly_resume_markdown"
            ]
            
            # Backfill any missing fields to avoid runtime key errors in Streamlit UI
            for key in required_keys:
                if key not in data:
                    fallback = self._get_fallback_analysis(resume_text, job_description)
                    data[key] = fallback[key]
                    
            return data
        except Exception as e:
            logger.error(f"Error querying Gemini API for resume analysis: {e}")
            return self._get_fallback_analysis(resume_text, job_description)

    def _get_fallback_analysis(self, text: str = "", job_desc: str = "") -> dict:
        score = 75 if text else 0
        
        # Build mock details
        missing_sections = ["Certifications", "Achievements"]
        detected_sections = {
            "Personal Information": "present" if text else "missing",
            "Summary": "present" if text else "missing",
            "Skills": "present" if text else "missing",
            "Education": "present" if text else "missing",
            "Experience": "present" if text else "missing",
            "Projects": "present" if text else "missing",
            "Certifications": "missing",
            "Achievements": "missing"
        }
        
        cover_letter = """Dear Hiring Team,

I am writing to express my enthusiastic interest in the Software Engineer role. With my background in building scalable web applications and analyzing complex data structures, I am confident in my ability to make an immediate impact on your engineering achievements.

Thank you for your time and consideration.

Sincerely,
Candidate"""

        markdown_resume = """# CANDIDATE PROFILE

## Professional Summary
An ambitious Software Engineer specializing in optimized algorithms, web services, and scalable database systems.

## Technical Skills
- **Languages:** Python, JavaScript, SQL
- **Frameworks:** FastAPI, React, Django
- **DevOps:** Docker, Git, CI/CD

## Experience
### Software Engineer Intern
* Orchestrated automated data pipeline ingestion, reducing operational latency by 25%.
* Collaborated with senior engineers to implement REST APIs in FastAPI.

## Projects
### High-Throughput Service
* Engineered distributed key-value storage system utilizing Redis and WebSockets.
"""

        return {
            "ats_score": score,
            "skills_score": score - 5 if score > 5 else 0,
            "resume_quality_score": score + 5 if score < 95 else 95,
            "readability_score": score + 2 if score < 98 else 98,
            "detected_sections": detected_sections,
            "missing_sections": missing_sections if text else [],
            "grammar_issues": [
                "Found passive voice in experience section. Recommendation: Use action-oriented phrasing.",
                "Missing clear impact metrics in project bullet points (e.g., 'improved by X%')."
            ] if text else ["Resume is empty. Please upload a document."],
            "professional_language_suggestions": [
                "Change passive bullet points to start with strong verbs like 'Spearheaded', 'Optimized', or 'Designed'.",
                "Ensure target technical stack terminology is correctly capitalized (e.g. 'PostgreSQL' instead of 'postgres')."
            ],
            "bullet_point_improvements": [
                {
                    "original": "Worked on database tables.",
                    "improved": "Refactored PostgreSQL database schemas, reducing query response metrics by 25%."
                },
                {
                    "original": "Wrote some scripts to fetch data.",
                    "improved": "Automated data harvesting pipelines in Python, saving 5 hours of manual team work weekly."
                }
            ],
            "weak_lines_rewritten": [
                {
                    "original": "Responsible for managing codebase changes.",
                    "improved": "Streamlined git branching policies and setup automation hooks, preventing deployment collision."
                }
            ],
            "optimized_keywords": [
                "Distributed Systems",
                "RESTful APIs",
                "CI/CD Pipelines",
                "Microservices"
            ],
            "missing_skills": ["AWS", "Kubernetes"] if job_desc else [],
            "missing_keywords": ["infrastructure as code", "automated testing"] if job_desc else [],
            "recommended_projects": [
                "Build a microservices-based chat app using WebSockets and Redis.",
                "Develop a vector search-based QA application over complex documentation."
            ],
            "recommended_certifications": [
                "AWS Certified Solutions Architect",
                "Certified Kubernetes Administrator (CKA)"
            ],
            "recommended_technical_skills": [
                "Docker",
                "Kubernetes",
                "FastAPI",
                "PostgreSQL"
            ],
            "recommended_soft_skills": [
                "Collaborative Problem Solving",
                "Technical Communication"
            ],
            "suggested_template": "Modern Minimalist: Streamlined layout prioritizing text hierarchy and bullet metrics.",
            "interview_questions": [
                "How do you design a database schema for high-throughput write workloads?",
                "Can you walk me through a challenging bug you debugged in your projects?"
            ],
            "cover_letter": cover_letter,
            "ats_friendly_resume_markdown": markdown_resume
        }

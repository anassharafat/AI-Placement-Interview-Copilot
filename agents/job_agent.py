import google.generativeai as genai
import json
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("JobAgent")

class JobAgent:
    """Agent that maps resume profile data to potential job recommendations and gaps analysis."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def recommend_jobs(self, resume_text: str, target_role: str) -> list:
        """Returns list of job roles matching candidate skills."""
        if not resume_text:
            return self._get_fallback_jobs(target_role)
            
        if not self.api_key:
            logger.warning("No Gemini API Key found. Returning mock job recommendations.")
            return self._get_fallback_jobs(target_role)
            
        prompt = f"""
        You are an expert career counselor. Map this candidate's resume keywords to recommendations for {target_role} roles.
        Generate exactly 4 diverse job title matches.
        Provide your response in JSON format. Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        [
            {{
                "title": "Software Engineer II - Backend",
                "company": "Stripe",
                "match_percentage": 85,
                "skills_required": ["Python", "Go", "Docker", "System Design"],
                "salary_estimation": "$135,000 - $165,000",
                "missing_skills": ["Go", "Kafka"]
            }}
        ]
        
        Candidate Resume context:
        {resume_text[:2000]}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            if isinstance(data, list) and len(data) > 0 and "title" in data[0]:
                return data
            return self._get_fallback_jobs(target_role)
        except Exception as e:
            logger.error(f"Error querying Gemini for job recommendations: {e}")
            return self._get_fallback_jobs(target_role)

    def _get_fallback_jobs(self, target_role: str = "") -> list:
        role = target_role or "Software Engineer"
        return [
            {
                "title": f"{role} (Generalist / Products)",
                "company": "Google",
                "match_percentage": 85,
                "skills_required": ["Algorithms", "Python/Java/C++", "System Architecture", "Unit Testing"],
                "salary_estimation": "$150,000 - $190,000",
                "missing_skills": ["Distributed Systems scale", "Large-scale caching"]
            },
            {
                "title": f"Junior {role} - Core Platforms",
                "company": "Microsoft",
                "match_percentage": 90,
                "skills_required": ["Object Oriented Design", "C# or C++", "Git", "SQL"],
                "salary_estimation": "$125,000 - $155,000",
                "missing_skills": ["Kubernetes", "Azure fundamentals"]
            },
            {
                "title": f"Backend Engineer - Cloud Applications",
                "company": "Amazon",
                "match_percentage": 78,
                "skills_required": ["Java or Python", "AWS services", "REST APIs", "NoSQL"],
                "salary_estimation": "$140,000 - $175,000",
                "missing_skills": ["AWS Lambda", "DynamoDB modeling"]
            },
            {
                "title": f"Full Stack {role} - Product Platforms",
                "company": "OpenAI",
                "match_percentage": 70,
                "skills_required": ["Python", "React", "Docker", "Vector Embeddings"],
                "salary_estimation": "$180,000 - $240,000",
                "missing_skills": ["React/TypeScript", "PyTorch fundamentals"]
            }
        ]

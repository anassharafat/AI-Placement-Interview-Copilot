import google.generativeai as genai
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("LinkedinAgent")

class LinkedinAgent:
    """Agent that analyzes LinkedIn profile contents to suggest updates for recruiter SEO."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def analyze(self, headline: str, about: str, skills_list: list) -> dict:
        """Analyzes profile elements and returns suggestions list."""
        if not headline and not about:
            return self._get_fallback_analysis()
            
        if not self.api_key:
            logger.warning("No Gemini API Key found. Returning mock LinkedIn profile analysis.")
            return self._get_fallback_analysis(headline, about, skills_list)
            
        skills_str = ", ".join(skills_list)
        prompt = f"""
        You are an expert personal branding coach and LinkedIn profiles auditor. Analyze the following details of a candidate's profile and construct a JSON optimization guide.
        Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "profile_url": "",
            "headline_score": 75,
            "about_score": 68,
            "skills_score": 80,
            "recruiter_visibility_score": 70,
            "headline_suggestions": ["Option 1", "Option 2"],
            "about_suggestions": ["Suggestion 1", "Suggestion 2"],
            "skills_suggestions": ["Add Skill 1", "Add Skill 2"],
            "visibility_tips": ["Tip 1", "Tip 2"],
            "network_growth_plan": ["Phase 1 plan", "Phase 2 plan"]
        }}
        
        LinkedIn Details:
        - Headline: {headline}
        - About: {about}
        - Current Skills: {skills_str}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            required_keys = ["headline_score", "about_score", "skills_score", "recruiter_visibility_score", "headline_suggestions", "about_suggestions"]
            if not all(k in data for k in required_keys):
                return self._get_fallback_analysis(headline, about, skills_list)
            return data
        except Exception as e:
            logger.error(f"Error querying Gemini for LinkedIn analysis: {e}")
            return self._get_fallback_analysis(headline, about, skills_list)

    def _get_fallback_analysis(self, headline: str = "", about: str = "", skills_list: list = None) -> dict:
        skills = skills_list or ["Python", "C++"]
        has_profile = bool(headline or about)
        
        return {
            "profile_url": "",
            "headline_score": 80 if headline else 0,
            "about_score": 70 if about else 0,
            "skills_score": 75 if skills_list else 0,
            "recruiter_visibility_score": 65 if has_profile else 0,
            "headline_suggestions": [
                f"Software Engineer Candidate | Specializing in {skills[0]} & Backend Architectures",
                f"Incoming Placement Scholar | Python Developer | FastAPI & ML Enthusiast",
                "Computer Science Student | Building scalable systems using Python and Docker | Open to opportunities"
            ] if has_profile else ["Please provide a headline to optimize."],
            "about_suggestions": [
                "Open with a strong elevator pitch summarizing target role interest and core stack.",
                "Structure your body paragraph into clear categories: 'Technical Stack', 'Achievements', and 'Hobbies / Drive'.",
                "Incorporate recruiter-optimized keywords like 'Distributed Systems', 'Agile Methodologies', and 'RESTful APIs'."
            ] if has_profile else ["Please provide an About section to optimize."],
            "skills_suggestions": [
                "System Design",
                "Cloud Infrastructures (AWS/GCP)",
                "Rest APIs",
                "Docker"
            ],
            "visibility_tips": [
                "Set your status to 'Open to Work' (visible to recruiters only).",
                "Frequently share small write-ups on projects or leetcode learnings to stimulate algorithm reach.",
                "Verify standard profile components: custom URL slug, professional headshot, and clean background banner."
            ],
            "network_growth_plan": [
                "Connect with alumni from your university working in target roles at top tech companies.",
                "Send personalized connection requests introducing yourself and seeking informational chats.",
                "Engage with target company hiring manager posts."
            ]
        }

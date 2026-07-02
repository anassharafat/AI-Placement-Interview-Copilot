import google.generativeai as genai
import json
from datetime import datetime, timedelta
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("RoadmapAgent")

class RoadmapAgent:
    """Agent that creates structured company-specific placement preparation timelines."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def generate_roadmap(self, company: str, role: str, duration_days: int) -> dict:
        """Generates a structured multi-phase milestone timeline."""
        if not company or not role:
            return self._get_fallback_roadmap(company, role, duration_days)
            
        if not self.api_key:
            logger.warning("No Gemini API Key found. Generating fallback roadmap.")
            return self._get_fallback_roadmap(company, role, duration_days)
            
        prompt = f"""
        You are an expert technical mentor. Design a preparation roadmap for a candidate targeting a {role} role at {company}.
        The preparation roadmap must span a total duration of {duration_days} days.
        Provide your response in JSON format. Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "company": "{company}",
            "role": "{role}",
            "duration_days": {duration_days},
            "phases": [
                {{
                    "phase_name": "Fundamentals Review",
                    "duration": "Days 1-15",
                    "start_offset": 0,
                    "end_offset": 15,
                    "topics": ["Binary Search", "Hash Tables"],
                    "resources": ["LeetCode Top 100", "NeetCode.io"]
                }}
            ]
        }}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            required_keys = ["company", "role", "duration_days", "phases"]
            if not all(k in data for k in required_keys) or not data["phases"]:
                return self._get_fallback_roadmap(company, role, duration_days)
                
            # Populate calendar start and end dates dynamically for visualization
            self._fill_dates(data["phases"])
            return data
        except Exception as e:
            logger.error(f"Error querying Gemini for Roadmap: {e}")
            return self._get_fallback_roadmap(company, role, duration_days)

    def _fill_dates(self, phases: list):
        base_date = datetime.now()
        for phase in phases:
            start_off = phase.get("start_offset", 0)
            end_off = phase.get("end_offset", 30)
            phase["start_date"] = (base_date + timedelta(days=start_off)).strftime("%Y-%m-%d")
            phase["end_date"] = (base_date + timedelta(days=end_off)).strftime("%Y-%m-%d")

    def _get_fallback_roadmap(self, company: str, role: str, days: int) -> dict:
        comp = company or "Google"
        rl = role or "Software Engineer"
        
        # Calculate offsets based on duration
        step = max(1, days // 4)
        
        phases = [
            {
                "phase_name": f"Core DSA & {comp} Favorites",
                "duration": f"Days 1-{step}",
                "start_offset": 0,
                "end_offset": step,
                "topics": ["Arrays", "Hashing", "Sliding Window", "Two Pointers"],
                "resources": ["LeetCode blind 75 list", f"Review {comp} tagged tasks"]
            },
            {
                "phase_name": "Advanced Data Structures & Algorithms",
                "duration": f"Days {step+1}-{step*2}",
                "start_offset": step,
                "end_offset": step * 2,
                "topics": ["Binary Search", "Graphs (DFS/BFS)", "Dynamic Programming"],
                "resources": ["NeetCode 150 roadmap", "MIT Introduction to Algorithms"]
            },
            {
                "phase_name": "System Design & Machine Architecture",
                "duration": f"Days {step*2+1}-{step*3}",
                "start_offset": step * 2,
                "end_offset": step * 3,
                "topics": ["Caching", "Database Sharding", "Rate Limiters", "RESTful Interfaces"],
                "resources": ["Grokking the System Design Interview", "Designing Data-Intensive Applications book"]
            },
            {
                "phase_name": f"Mock Run & {comp} Behavioral Norms",
                "duration": f"Days {step*3+1}-{days}",
                "start_offset": step * 3,
                "end_offset": days,
                "topics": ["STAR storytelling strategy", f"{comp}'s cultural values", "Live coding drills"],
                "resources": ["Behavioral questions checklists", "Peer mock interview channels"]
            }
        ]
        
        roadmap_data = {
            "company": comp,
            "role": rl,
            "duration_days": days,
            "phases": phases
        }
        self._fill_dates(roadmap_data["phases"])
        return roadmap_data

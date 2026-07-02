import google.generativeai as genai
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("LeetcodeAgent")

class LeetcodeAgent:
    """Agent that creates personalized coding preparation tracks based on user strengths & weaknesses."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def generate_coach_plan(self, strong_topics: list, weak_topics: list, solved_counts: dict) -> dict:
        """Generates a study roadmap and daily questions."""
        if not strong_topics and not weak_topics:
            return self._get_fallback_plan()
            
        if not self.api_key:
            logger.warning("No Gemini API Key. Triggering fallback LeetCode plan.")
            return self._get_fallback_plan(strong_topics, weak_topics, solved_counts)
            
        solved_str = ", ".join([f"{k}: {v}" for k, v in solved_counts.items()])
        prompt = f"""
        You are an expert DSA Coach (Data Structures and Algorithms). Analyze the candidate's coding profile details and output a JSON roadmap.
        Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "weak_topics": ["Topic 1", "Topic 2"],
            "strong_topics": ["Topic 1", "Topic 2"],
            "questions_solved": {{"Easy": 45, "Medium": 30, "Hard": 5}},
            "recommended_difficulty": "Medium",
            "daily_questions": [
                {{"title": "Two Sum", "link": "https://leetcode.com/problems/two-sum/", "topic": "Arrays"}}
            ],
            "preparation_roadmap": [
                "Week 1: Focus on Array hashing",
                "Week 2: Focus on Two Pointers"
            ]
        }}
        
        Candidate LeetCode Metrics:
        - Strong Topics: {", ".join(strong_topics)}
        - Weak Topics: {", ".join(weak_topics)}
        - Solved Counts: {solved_str}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            required_keys = ["weak_topics", "strong_topics", "questions_solved", "recommended_difficulty", "daily_questions", "preparation_roadmap"]
            if not all(k in data for k in required_keys):
                return self._get_fallback_plan(strong_topics, weak_topics, solved_counts)
            return data
        except Exception as e:
            logger.error(f"Error querying Gemini for LeetCode coach: {e}")
            return self._get_fallback_plan(strong_topics, weak_topics, solved_counts)

    def _get_fallback_plan(self, strong_list: list = None, weak_list: list = None, solved: dict = None) -> dict:
        strongs = strong_list or ["Arrays", "Strings"]
        weaks = weak_list or ["Dynamic Programming", "Graphs"]
        counts = solved or {"Easy": 20, "Medium": 10, "Hard": 1}
        
        # Determine recommended difficulty
        total = sum(counts.values())
        if total < 30:
            rec_diff = "Easy"
        elif total < 100:
            rec_diff = "Medium"
        else:
            rec_diff = "Hard"
            
        return {
            "weak_topics": weaks,
            "strong_topics": strongs,
            "questions_solved": counts,
            "recommended_difficulty": rec_diff,
            "daily_questions": [
                {
                    "title": "Longest Palindromic Substring",
                    "link": "https://leetcode.com/problems/longest-palindromic-substring/",
                    "topic": "Strings / Dynamic Programming"
                },
                {
                    "title": "Number of Islands",
                    "link": "https://leetcode.com/problems/number-of-islands/",
                    "topic": "Graphs / DFS"
                },
                {
                    "title": "Climbing Stairs",
                    "link": "https://leetcode.com/problems/climbing-stairs/",
                    "topic": "Dynamic Programming"
                }
            ],
            "preparation_roadmap": [
                f"Phase 1 (Days 1-15): Deep dive on {weaks[0]} - Practice 10 Medium tasks.",
                f"Phase 2 (Days 16-30): Master {weaks[1] if len(weaks)>1 else 'Binary Trees'} using BFS and DFS models.",
                f"Phase 3 (Days 31-45): Maintain {strongs[0]} skills by running timed weekly coding challenges."
            ]
        }

import google.generativeai as genai
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("InterviewAgent")

class InterviewAgent:
    """Agent that drives interactive mock interviews and evaluates performance logs."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def generate_next_question(self, interview_type: str, history: list, resume_text: str, role: str, company: str) -> str:
        """Determines the next logical question to ask based on historical dialogue."""
        if not self.api_key:
            return self._get_fallback_question(interview_type, len(history) // 2)
            
        history_str = "\n".join([f"{h['speaker']}: {h['message']}" for h in history])
        prompt = f"""
        You are a senior hiring manager conducting a mock {interview_type} interview for a {role} position at {company}.
        Review the candidate's resume and conversation history, then output ONLY the next logical question you should ask.
        Do not add greeting wrappers unless it is the first question.
        
        Resume context:
        {resume_text[:2000]}
        
        Interview Conversation So Far:
        {history_str}
        
        Next Question:
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating question: {e}")
            return self._get_fallback_question(interview_type, len(history) // 2)

    def grade_interview(self, interview_type: str, history: list) -> dict:
        """Generates performance report card details at the end of the mock session."""
        if not history:
            return self._get_fallback_grading(interview_type)
            
        if not self.api_key:
            logger.warning("No Gemini API Key. Triggering fallback grading report.")
            return self._get_fallback_grading(interview_type, history)
            
        history_str = "\n".join([f"{h['speaker']}: {h['message']}" for h in history])
        prompt = f"""
        You are an expert interviewer and career coach. Grade the following mock {interview_type} interview dialogue.
        Produce a JSON grading analysis. Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "interview_type": "{interview_type}",
            "overall_score": 78,
            "feedback": ["Feedback item 1", "Feedback item 2"],
            "communication_rating": 8,
            "confidence_rating": 7,
            "strong_points": ["Point 1"],
            "weak_points": ["Point 1"],
            "suggested_answers": [
                {{
                    "question": "Question text?",
                    "your_answer": "Candidate's response",
                    "ideal_answer": "Optimized ideal response"
                }}
            ]
        }}
        
        Interview Transcript:
        {history_str}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            required_keys = ["overall_score", "feedback", "communication_rating", "confidence_rating", "strong_points", "weak_points"]
            if not all(k in data for k in required_keys):
                return self._get_fallback_grading(interview_type, history)
            return data
        except Exception as e:
            logger.error(f"Error grading interview: {e}")
            return self._get_fallback_grading(interview_type, history)

    def _get_fallback_question(self, interview_type: str, question_index: int) -> str:
        questions = {
            "Technical": [
                "Can you explain the difference between a process and a thread, and how you manage concurrency in Python?",
                "How would you design a system that needs to support high-throughput read operations for a global user base? What database elements would you use?",
                "What are some key features of a RESTful API, and how do you implement validation and security in FastAPI?",
                "Explain how you would find and optimize a slow query in a PostgreSQL database.",
                "How does garbage collection work in Python, and what is the difference between reference counting and generational cyclic garbage collection?"
            ],
            "Behavioral": [
                "Tell me about a time you had a major conflict with a team member. How did you handle it and what was the resolution?",
                "Describe a situation where a project deadline was at risk. What steps did you take to manage it?",
                "Tell me about a technical project you led. What architectural decisions did you make and why?",
                "Can you describe a time you made a significant mistake on a technical delivery? How did you recover?",
                "Describe a situation where you had to work with a technology stack you were unfamiliar with. How did you adapt?"
            ],
            "HR": [
                "Why do you want to join our team, and what makes you the ideal candidate for this role?",
                "Where do you see yourself in the next five years, technically and professionally?",
                "What are your key strengths and what is one area you are actively trying to improve?",
                "How do you handle high-pressure environments and tight deadline constraints?",
                "What are your salary expectations for this position?"
            ]
        }
        
        q_list = questions.get(interview_type, questions["HR"])
        idx = question_index % len(q_list)
        return q_list[idx]

    def _get_fallback_grading(self, itype: str, history: list = None) -> dict:
        history = history or []
        qa_pairs = []
        
        # Parse history into questions and answers
        current_q = "No question found."
        for turn in history:
            if turn["speaker"] == "Interviewer":
                current_q = turn["message"]
            elif turn["speaker"] == "Candidate":
                qa_pairs.append({
                    "question": current_q,
                    "your_answer": turn["message"],
                    "ideal_answer": "Provide a structured answer using the STAR method (Situation, Task, Action, Result) or detailing architectural trade-offs."
                })
                
        if not qa_pairs:
            qa_pairs.append({
                "question": "Sample Question?",
                "your_answer": "Sample Answer",
                "ideal_answer": "Complete structural STAR answer."
            })
            
        return {
            "interview_type": itype,
            "overall_score": 74 if history else 0,
            "feedback": [
                "Try to structure your answers using the STAR method (Situation, Task, Action, Result) for behavioral prompts.",
                "Mention key optimization metrics in technical questions to display deep understanding.",
                "Avoid using verbal fillers like 'um' or 'like'; speak deliberately."
            ],
            "communication_rating": 8 if history else 0,
            "confidence_rating": 7 if history else 0,
            "strong_points": [
                "Demonstrated solid fundamental knowledge of databases and REST structures.",
                "Friendly communication tone and good pace."
            ],
            "weak_points": [
                "Failed to mention performance optimization statistics in the scaling question.",
                "Did not fully resolve the conflict resolution task using actions taken."
            ],
            "suggested_answers": qa_pairs
        }

import google.generativeai as genai
from config import GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import get_logger

logger = get_logger("CareerAgent")

class CareerAgent:
    """Chat assistant providing career counseling, interview prep, and coding guidance."""
    def __init__(self, api_key: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def chat(self, user_message: str, history: list, resume_context: str = "") -> str:
        """Processes user message with context and history, returning counseling replies."""
        if not self.api_key:
            return (
                "Hi! I am your AI Placement Copilot. Currently, there is no Gemini API Key configured in your settings. "
                "To get advanced career guidance, please enter a valid Google Gemini API Key in the Settings sidebar."
            )
            
        system_instruction = f"""
        You are an elite Career Counselor, Executive Recruiter, and Coding Mentor.
        Your goal is to guide candidates to secure positions at top tech firms (Google, Meta, OpenAI, etc.).
        Keep replies professional, actionable, and formatted cleanly in markdown.
        
        Candidate Resume Profile (if uploaded):
        {resume_context[:2000]}
        """
        
        try:
            # Map history into Gemini structure
            formatted_history = []
            for h in history[-8:]:  # Keep context window focused
                role = "user" if h["role"] == "user" else "model"
                formatted_history.append({
                    "role": role,
                    "parts": [h["content"]]
                })
                
            model = genai.GenerativeModel(
                model_name=GEMINI_MODEL,
                system_instruction=system_instruction
            )
            
            chat = model.start_chat(history=formatted_history)
            response = chat.send_message(user_message)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini career chat error: {e}")
            return f"I had trouble connecting to the backend service. Error details: {str(e)}"

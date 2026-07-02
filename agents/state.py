from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    """The shared state structure containing data gathered from all agents."""
    resume_text: str
    target_role: str
    target_company: str
    resume_analysis: Optional[Dict[str, Any]]
    ats_score: Optional[Dict[str, Any]]
    github_data: Optional[Dict[str, Any]]
    linkedin_data: Optional[Dict[str, Any]]
    leetcode_data: Optional[Dict[str, Any]]
    interview_history: Optional[List[Dict[str, Any]]]
    career_roadmap: Optional[Dict[str, Any]]
    job_recommendations: Optional[List[Dict[str, Any]]]
    salary_prediction: Optional[Dict[str, Any]]
    analytics: Optional[Dict[str, Any]]
    current_agent: str
    messages: List[Dict[str, Any]]  # Chat history: [{"role": "user/assistant/agent", "content": "..."}]
    errors: List[str]

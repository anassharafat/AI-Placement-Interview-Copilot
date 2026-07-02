from pydantic import BaseModel, Field, EmailStr
from typing import List, Dict, Any, Optional

class UserProfileSchema(BaseModel):
    name: str = Field(..., min_length=1, description="Student's name")
    email: EmailStr = Field(..., description="Student's email address")
    target_role: str = Field("Software Engineer", description="Placement target role")
    target_company: str = Field("Google", description="Placement target company")

class ResumeSectionSchema(BaseModel):
    section_name: str
    detected: bool
    content: str
    suggestions: List[str]

class ResumeAnalysisSchema(BaseModel):
    overall_quality_score: int = Field(..., ge=0, le=100)
    grammar_issues: List[str]
    missing_sections: List[str]
    suggested_skills: List[str]
    achievement_improvements: List[Dict[str, str]]  # list of {"original": "...", "improved": "..."}
    project_ideas: List[str]
    experience_tips: List[str]
    education_tips: List[str]
    optimized_keywords: List[str]

class AtsScanSchema(BaseModel):
    overall_score: int = Field(..., ge=0, le=100)
    formatting_score: int = Field(..., ge=0, le=100)
    keyword_score: int = Field(..., ge=0, le=100)
    section_score: int = Field(..., ge=0, le=100)
    readability_score: int = Field(..., ge=0, le=100)
    recommendations: List[str]
    missing_keywords: List[str]

class GithubRepoSchema(BaseModel):
    name: str
    stars: int
    forks: int
    languages: List[str]
    readme_quality_score: int
    refactoring_tips: List[str]

class GithubReportSchema(BaseModel):
    username: str
    overall_score: int = Field(..., ge=0, le=100)
    repo_quality_score: int = Field(..., ge=0, le=100)
    commit_frequency_score: int = Field(..., ge=0, le=100)
    stars_forks_score: int = Field(..., ge=0, le=100)
    languages_used: Dict[str, int]
    repositories: List[GithubRepoSchema]
    improvements: List[str]

class LinkedinReportSchema(BaseModel):
    profile_url: Optional[str] = None
    headline_score: int = Field(..., ge=0, le=100)
    about_score: int = Field(..., ge=0, le=100)
    skills_score: int = Field(..., ge=0, le=100)
    recruiter_visibility_score: int = Field(..., ge=0, le=100)
    headline_suggestions: List[str]
    about_suggestions: List[str]
    skills_suggestions: List[str]
    visibility_tips: List[str]
    network_growth_plan: List[str]

class LeetcodeProfileSchema(BaseModel):
    weak_topics: List[str]
    strong_topics: List[str]
    questions_solved: Dict[str, int]  # e.g., {"Easy": 45, "Medium": 30, "Hard": 5}
    recommended_difficulty: str
    daily_questions: List[Dict[str, str]]  # list of {"title": "...", "link": "...", "topic": "..."}
    preparation_roadmap: List[str]

class InterviewTurnSchema(BaseModel):
    speaker: str  # "Interviewer" or "Candidate"
    message: str
    timestamp: str

class InterviewReportSchema(BaseModel):
    interview_type: str  # HR, Technical, Behavioral
    overall_score: int = Field(..., ge=0, le=100)
    feedback: List[str]
    communication_rating: int = Field(..., ge=0, le=10)
    confidence_rating: int = Field(..., ge=0, le=10)
    strong_points: List[str]
    weak_points: List[str]
    suggested_answers: List[Dict[str, str]]  # list of {"question": "...", "your_answer": "...", "ideal_answer": "..."}

class RoadmapSchema(BaseModel):
    company: str
    role: str
    duration_days: int
    phases: List[Dict[str, Any]]  # list of {"phase_name": "...", "timeline": "...", "topics": [...], "resources": [...]}

class SettingsSchema(BaseModel):
    dark_mode: bool
    api_key_gemini: str
    api_key_github: str

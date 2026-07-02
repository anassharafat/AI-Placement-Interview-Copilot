from langgraph.graph import StateGraph, END
from agents.state import AgentState
from agents.resume_agent import ResumeAgent
from agents.ats_agent import AtsAgent
from agents.github_agent import GithubAgent
from agents.linkedin_agent import LinkedinAgent
from agents.leetcode_agent import LeetcodeAgent
from agents.job_agent import JobAgent
from agents.salary_agent import SalaryAgent
from agents.roadmap_agent import RoadmapAgent

def build_profile_pipeline(api_key: str = None):
    """Assembles a sequential multi-agent LangGraph workflow for candidates audits."""
    # 1. Initialize agents
    resume_agent = ResumeAgent(api_key=api_key)
    ats_agent = AtsAgent(api_key=api_key)
    github_agent = GithubAgent(api_key=api_key)
    linkedin_agent = LinkedinAgent(api_key=api_key)
    leetcode_agent = LeetcodeAgent(api_key=api_key)
    job_agent = JobAgent(api_key=api_key)
    salary_agent = SalaryAgent()
    roadmap_agent = RoadmapAgent(api_key=api_key)
    
    # 2. Define node function processors
    def process_resume(state: AgentState):
        analysis = resume_agent.analyze(state["resume_text"])
        return {"resume_analysis": analysis, "current_agent": "ResumeAgent"}
        
    def process_ats(state: AgentState):
        # Scan resume against role specification
        target = state.get("target_role") or "Software Engineer"
        ats = ats_agent.scan(state["resume_text"], f"Position: {target}. Requirements: Coding, cloud architectures, database design.")
        return {"ats_score": ats, "current_agent": "AtsAgent"}
        
    def process_github(state: AgentState):
        github_data = state.get("github_data") or {}
        username = github_data.get("username", "")
        if username:
            data = github_agent.analyze(username)
            return {"github_data": data, "current_agent": "GithubAgent"}
        # Skip gracefully if no username
        return {"current_agent": "GithubAgent"}
        
    def process_leetcode(state: AgentState):
        leetcode_data = state.get("leetcode_data") or {}
        strong = leetcode_data.get("strong_topics") or ["Arrays"]
        weak = leetcode_data.get("weak_topics") or ["Graphs"]
        solved = leetcode_data.get("questions_solved") or {"Easy": 10, "Medium": 5, "Hard": 0}
        
        plan = leetcode_agent.generate_coach_plan(strong, weak, solved)
        return {"leetcode_data": plan, "current_agent": "LeetcodeAgent"}
        
    def process_job(state: AgentState):
        jobs = job_agent.recommend_jobs(state["resume_text"], state.get("target_role", "Software Engineer"))
        return {"job_recommendations": jobs, "current_agent": "JobAgent"}
        
    def process_salary(state: AgentState):
        skills = state.get("resume_analysis", {}).get("optimized_keywords", [])
        salary = salary_agent.predict_salary(1, skills, state.get("target_company", "Google"))
        return {"salary_prediction": salary, "current_agent": "SalaryAgent"}
        
    def process_roadmap(state: AgentState):
        comp = state.get("target_company", "Google")
        role = state.get("target_role", "Software Engineer")
        roadmap = roadmap_agent.generate_roadmap(comp, role, 90)
        return {"career_roadmap": roadmap, "current_agent": "RoadmapAgent"}

    # 3. Setup LangGraph state machine
    workflow = StateGraph(AgentState)
    
    # 4. Add nodes to execution structure
    workflow.add_node("resume_node", process_resume)
    workflow.add_node("ats_node", process_ats)
    workflow.add_node("github_node", process_github)
    workflow.add_node("leetcode_node", process_leetcode)
    workflow.add_node("job_node", process_job)
    workflow.add_node("salary_node", process_salary)
    workflow.add_node("roadmap_node", process_roadmap)
    
    # 5. Connect node edges
    workflow.set_entry_point("resume_node")
    workflow.add_edge("resume_node", "ats_node")
    workflow.add_edge("ats_node", "github_node")
    workflow.add_edge("github_node", "leetcode_node")
    workflow.add_edge("leetcode_node", "job_node")
    workflow.add_edge("job_node", "salary_node")
    workflow.add_edge("salary_node", "roadmap_node")
    workflow.add_edge("roadmap_node", END)
    
    # 6. Compile state graph
    return workflow.compile()

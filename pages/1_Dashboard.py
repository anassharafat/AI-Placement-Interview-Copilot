import streamlit as st
import os
from database.database import (
    get_default_user, 
    get_latest_resume, 
    get_latest_github_analysis, 
    get_latest_linkedin_analysis,
    get_latest_leetcode_profile,
    get_interviews,
    log_analytics_event
)
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart
from agents.workflow import build_profile_pipeline

st.set_page_config(page_title="Dashboard - Placement Copilot", page_icon="📈", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("DashboardPage")

# Ensure user is loaded
user = get_default_user()
if not user:
    st.error("No default candidate profile found in SQLite. Please configure Profile on the landing page.")
    st.stop()

st.markdown('<h1 class="gradient-header">📊 Placement Readiness Dashboard</h1>', unsafe_allow_html=True)
st.write(f"Welcome back, **{user['name']}**. Target: **{user['target_role']}** at **{user['target_company']}**.")

# Retrieve latest data from DB
resume = get_latest_resume(user["id"])
github = get_latest_github_analysis(user["id"])
linkedin = get_latest_linkedin_analysis(user["id"])
leetcode = get_latest_leetcode_profile(user["id"])
interviews = get_interviews(user["id"])

# 1. Multi-Agent Run Panel
st.write("---")
st.markdown('<div class="premium-card">', unsafe_allow_html=True)
st.subheader("🤖 LangGraph Multi-Agent Audit Pipeline")
st.write("Run our coordinated AI Agents sequentially on your current profile to recalculate all placement analytics scores.")

if st.button("🚀 Run Complete Profile Audit"):
    if not resume:
        st.warning("Please upload a resume under the Resume Analyzer first before executing the audit pipeline.")
    else:
        with st.spinner("LangGraph running agent node calculations (Resume -> ATS -> GitHub -> LeetCode -> Jobs -> Salaries -> Roadmaps)..."):
            try:
                # Build initial state
                initial_state = {
                    "resume_text": resume["raw_text"],
                    "target_role": user["target_role"],
                    "target_company": user["target_company"],
                    "github_data": {"username": github["username"]} if github else {"username": "demo-candidate"},
                    "leetcode_data": {
                        "strong_topics": leetcode["strong_topics"] if leetcode else [],
                        "weak_topics": leetcode["weak_topics"] if leetcode else [],
                        "questions_solved": leetcode["questions_solved"] if leetcode else {}
                    },
                    "linkedin_data": {"profile_url": linkedin["profile_url"]} if linkedin else {},
                    "resume_analysis": None,
                    "ats_score": None,
                    "interview_history": [],
                    "career_roadmap": None,
                    "job_recommendations": [],
                    "salary_prediction": None,
                    "analytics": None,
                    "current_agent": "",
                    "messages": [],
                    "errors": []
                }
                
                # Build and run LangGraph compiled pipeline
                pipeline = build_profile_pipeline(st.session_state.api_key_gemini)
                final_state = pipeline.invoke(initial_state)
                
                # Log success event
                log_analytics_event(user["id"], "run_audit_pipeline", {"status": "success"})
                st.success("LangGraph finished execution! Refreshing dashboard metrics...")
                st.rerun()
            except Exception as e:
                logger.error(f"Failed pipeline run: {e}")
                st.error(f"Audit execution faulted: {str(e)}")
st.markdown('</div>', unsafe_allow_html=True)

# 2. Main KPI Metrics Layout
st.subheader("🔑 High-Level Performance Metrics")

# Default placeholders if no evaluations run yet
res_score = resume["parsed_json"].get("overall_quality_score", 0) if resume else 0
github_score = github.get("score", 0) if github else 0
linkedin_score = linkedin.get("recruiter_visibility_score", 0) if linkedin else 0
iv_score = int(interviews[0]["overall_score"]) if interviews else 0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig1 = create_gauge_chart(res_score, "Resume Quality", "#3b82f6")
    st.plotly_chart(fig1, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
with kpi2:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig2 = create_gauge_chart(github_score, "GitHub Quality", "#10b981")
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with kpi3:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig3 = create_gauge_chart(linkedin_score, "LinkedIn SEO Strength", "#8b5cf6")
    st.plotly_chart(fig3, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with kpi4:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig4 = create_gauge_chart(iv_score, "Interview Readiness", "#f59e0b")
    st.plotly_chart(fig4, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# 3. Action Items list
st.subheader("📋 Top Action Items & Gaps")

col_left, col_right = st.columns(2)

with col_left:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 🛠️ Placement Improvement Tasks")
    has_tasks = False
    
    if resume and resume["parsed_json"].get("missing_sections"):
        has_tasks = True
        st.markdown(f"**Resume Fix:** Add missing section: `{', '.join(resume['parsed_json']['missing_sections'])}`.")
        
    if github and github.get("improvements"):
        has_tasks = True
        st.markdown(f"**GitHub Update:** {github['improvements'][0]}")
        
    if linkedin and linkedin.get("suggestions"):
        has_tasks = True
        st.markdown(f"**LinkedIn Edit:** {linkedin['suggestions'].get('headline_suggestions', ['Optimize headline'])[0]}")
        
    if not has_tasks:
        st.info("Run the audit pipeline above or complete individual analyzer pages to list action plans.")
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 📚 Target Placement Benchmarks")
    st.markdown(f"🎯 **Target Role:** {user['target_role']}")
    st.markdown(f"🏢 **Target Company:** {user['target_company']}")
    st.markdown(f"📈 **Target Skill Benchmark:** Algorithms, Web frameworks, System Architecture")
    st.markdown('</div>', unsafe_allow_html=True)

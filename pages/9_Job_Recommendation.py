import streamlit as st
import pandas as pd
import plotly.express as px
from database.database import get_default_user, get_latest_resume, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from agents.job_agent import JobAgent
from agents.salary_agent import SalaryAgent

st.set_page_config(page_title="Jobs & Salary - Placement Copilot", page_icon="💼", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("JobRecommendationPage")

user = get_default_user()
if not user:
    st.error("No defaults found.")
    st.stop()

st.markdown('<h1 class="gradient-header">💼 Job Recommendations & Salary Estimator</h1>', unsafe_allow_html=True)
st.write("Extract parameters from your resume profile to view matched roles, analyze missing skills, and calculate salary projections.")

resume = get_latest_resume(user["id"])

if not resume:
    st.warning("⚠️ No resume found. Please upload your resume in the **Resume Analyzer** page first before calculating recommendations.")
    st.stop()

# 1. Fetch Job Recommendations
st.subheader("🎯 Matched Placement Roles")
with st.spinner("Analyzing resume content and matching current market roles..."):
    try:
        j_agent = JobAgent(api_key=st.session_state.api_key_gemini)
        jobs = j_agent.recommend_jobs(resume["raw_text"], user["target_role"])
    except Exception as e:
        logger.error(f"Failed to fetch job recommendations: {e}")
        jobs = []
        
if jobs:
    # Display cards grid
    c_grid1, c_grid2 = st.columns(2)
    for idx, job in enumerate(jobs):
        col = c_grid1 if idx % 2 == 0 else c_grid2
        with col:
            st.markdown(f"""
            <div class="premium-card">
                <span style="float: right; color: #10b981; font-weight: bold; font-size: 16px;">{job.get('match_percentage', 80)}% Match</span>
                <h4 style="margin: 0 0 5px 0; color: #1e3a8a;">{job.get('title', 'Role')}</h4>
                <strong style="color: #64748b;">🏢 {job.get('company', 'Company')}</strong><br>
                <span style="font-size: 13px; color: #f59e0b; font-weight: bold;">💰 Est: {job.get('salary_estimation', 'N/A')}</span>
                <div style="margin-top: 10px; font-size: 13px;">
                    <strong>Core Stack:</strong> {", ".join([f"<code>{s}</code>" for s in job.get('skills_required', [])])}<br>
                    <strong style="color: #ef4444;">Missing Skills:</strong> {", ".join([f"<code>{m}</code>" for m in job.get('missing_skills', [])]) if job.get('missing_skills') else 'None!'}
                </div>
            </div>
            """, unsafe_allow_html=True)
else:
    st.info("No jobs matched at this time.")

st.write("---")

# 2. Predictive Salary Modeler
st.subheader("📈 Scikit-Learn Salary Estimator Model")
st.write("Our predictive model evaluates salary impact based on experience, target tech stacks, and cloud architectures:")

with st.spinner("Calculating predictive parameters..."):
    try:
        s_agent = SalaryAgent()
        skills = resume["parsed_json"].get("optimized_keywords", [])
        pred_data = s_agent.predict_salary(1, skills, user["target_company"])
    except Exception as e:
        logger.error(f"Salary predictive calculation failed: {e}")
        pred_data = None

if pred_data:
    sc_col1, sc_col2 = st.columns([1, 1])
    
    with sc_col1:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("💰 Projected Compensation")
        st.markdown(f"<h2 style='color:#10b981;'>{pred_data.get('salary_range')}</h2>", unsafe_allow_html=True)
        st.write("Calculated salary is a projection for technical candidates based on regression models.")
        
        st.write("**Model Coefficients weights:**")
        coef = pred_data.get("coefficients", {})
        st.write(f"- Experience impact per year: `+${coef.get('experience_per_year', 0):,}`")
        st.write(f"- System Design capability: `+${coef.get('system_design_skills', 0):,}`")
        st.write(f"- AI / ML stack premium: `+${coef.get('ai_ml_skills', 0):,}`")
        st.write(f"- Top tech brand multiplier: `+${coef.get('big_tech_bonus', 0):,}`")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with sc_col2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Render a horizontal Plotly bar chart displaying salary contribution components
        impact = pred_data.get("impact_breakdown", {})
        df_impact = pd.DataFrame({
            "Component": list(impact.keys()),
            "Salary Contribution (USD)": list(impact.values())
        })
        
        fig = px.bar(
            df_impact, 
            y="Component", 
            x="Salary Contribution (USD)", 
            orientation="h",
            title="Compensation Elements Contribution Breakdown",
            color="Salary Contribution (USD)",
            color_continuous_scale="Viridis"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=40, b=20),
            height=260
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

import streamlit as st
from database.database import get_default_user, get_latest_resume, save_ats_scan, get_ats_scans, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart
from agents.ats_agent import AtsAgent

st.set_page_config(page_title="ATS Checker - Placement Copilot", page_icon="🎯", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("AtsPage")

user = get_default_user()
if not user:
    st.error("No candidate profile found. Define profile settings first.")
    st.stop()

st.markdown('<h1 class="gradient-header">🎯 Applicant Tracking System (ATS) Checker</h1>', unsafe_allow_html=True)
st.write("Compare your resume content directly against any target job description to evaluate formatting, keyword matches, and readability scores.")

resume = get_latest_resume(user["id"])

if not resume:
    st.warning("⚠️ No resume found. Please upload your resume in the **Resume Analyzer** page first before matching.")
    st.stop()

# Split page layout
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown('<div class="premium-card" style="height:100%;">', unsafe_allow_html=True)
    st.subheader("📝 Job Description input")
    job_desc = st.text_area("Paste target job specifications here:", height=250, placeholder="We are looking for a Software Engineer with experience in Python, FastAPI, Docker, and SQL optimization...")
    
    run_scan = st.button("Run ATS Matching Check")
    st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown('<div class="premium-card" style="height:100%;">', unsafe_allow_html=True)
    st.subheader("ℹ️ Understanding ATS Scores")
    st.markdown("""
    - **Keyword Score**: Measures match rates against skills, languages, and tools described in the role specifications.
    - **Formatting Score**: Audits potential visual syntax bugs like multi-column shapes, templates, or graphics that confuse scanner parsers.
    - **Section Score**: Verifies standard structural segments (Experience, Education, Projects).
    - **Readability Score**: Assesses sentence complexity levels.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

if run_scan:
    if not job_desc.strip():
        st.error("Please enter a valid job description text to run the check.")
    else:
        with st.spinner("ATS scanning engine running parsing logic..."):
            try:
                agent = AtsAgent(api_key=st.session_state.api_key_gemini)
                scan_results = agent.scan(resume["raw_text"], job_desc)
                
                # Save scan record in DB
                save_ats_scan(user["id"], job_desc, scan_results)
                log_analytics_event(user["id"], "run_ats_scan", {"score": scan_results.get("overall_score", 0)})
                st.success("ATS scan complete!")
            except Exception as e:
                logger.error(f"Error matching ATS: {e}")
                st.error(f"ATS Checker failed: {str(e)}")

# Load latest scan reports
scans = get_ats_scans(user["id"])

if scans:
    latest_scan = scans[0]
    results = latest_scan["score_details"]
    
    st.write("---")
    st.subheader("📊 Latest ATS Matching Analysis Results")
    
    res1, res2 = st.columns([1, 2])
    
    with res1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Render main gauge
        o_score = results.get("overall_score", 0)
        fig = create_gauge_chart(o_score, "Overall Match Score", "#10b981")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with res2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("⚡ Score Breakdown")
        
        m_col1, m_col2 = st.columns(2)
        m_col1.metric("Keyword Match", f"{results.get('keyword_score', 0)} / 100")
        m_col1.metric("Formatting Quality", f"{results.get('formatting_score', 0)} / 100")
        m_col2.metric("Structural Verification", f"{results.get('section_score', 0)} / 100")
        m_col2.metric("Readability Rating", f"{results.get('readability_score', 0)} / 100")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Recommendations & Missing Keywords
    st.subheader("💡 ATS Optimization Guide")
    rec_col, key_col = st.columns(2)
    
    with rec_col:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **Critical Adjustments:**")
        recs = results.get("recommendations", [])
        for r in recs:
            st.write(f"- {r}")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with key_col:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **Missing Keywords detected:**")
        m_keys = results.get("missing_keywords", [])
        if m_keys:
            st.write(", ".join([f"`{k}`" for k in m_keys]))
        else:
            st.write("✅ None! Your resume keywords match the job description perfectly.")
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No ATS scans logged yet. Input a target job description above and hit 'Run' to begin.")

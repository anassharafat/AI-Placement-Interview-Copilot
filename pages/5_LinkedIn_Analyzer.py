import streamlit as st
from database.database import get_default_user, save_linkedin_analysis, get_latest_linkedin_analysis, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart
from agents.linkedin_agent import LinkedinAgent

st.set_page_config(page_title="LinkedIn Analyzer - Placement Copilot", page_icon="🔗", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("LinkedinPage")

user = get_default_user()
if not user:
    st.error("No default candidate profile found.")
    st.stop()

st.markdown('<h1 class="gradient-header">🔗 LinkedIn Profile Optimizer</h1>', unsafe_allow_html=True)
st.write("Optimize your personal branding for tech recruiters. Audit your headline indexing, summary/about story formatting, and skill keywords.")

latest = get_latest_linkedin_analysis(user["id"])
default_headline = latest["suggestions"].get("headline", "") if latest and "headline" in latest["suggestions"] else ""
default_about = latest["suggestions"].get("about", "") if latest and "about" in latest["suggestions"] else ""

# Input details
col_in1, col_in2 = st.columns(2)

with col_in1:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    headline_in = st.text_area("Your Current LinkedIn Headline:", value=default_headline, placeholder="e.g. Computer Science Student at XYZ University", height=100)
    st.markdown('</div>', unsafe_allow_html=True)

with col_in2:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    about_in = st.text_area("Your 'About' / Summary Section:", value=default_about, placeholder="e.g. I am passionate about coding and building web applications...", height=100)
    st.markdown('</div>', unsafe_allow_html=True)

skills_in = st.text_input("Enter Core Skills (comma-separated):", placeholder="e.g. Python, SQL, FastAPI, Docker")

if st.button("Optimize LinkedIn Profile"):
    if not headline_in.strip() and not about_in.strip():
        st.error("Please fill in at least one profile section (Headline or About).")
    else:
        with st.spinner("Analyzing profile structures and matching search algorithms..."):
            try:
                skills_list = [s.strip() for s in skills_in.split(",") if s.strip()]
                agent = LinkedinAgent(api_key=st.session_state.api_key_gemini)
                results = agent.analyze(headline_in, about_in, skills_list)
                
                # Save records
                save_linkedin_analysis(
                    user["id"],
                    "https://linkedin.com/in/demo",
                    headline_in,
                    about_in,
                    results
                )
                
                log_analytics_event(user["id"], "linkedin_analyze", {"score": results.get("recruiter_visibility_score", 0)})
                st.success("LinkedIn branding guide created!")
                st.rerun()
            except Exception as e:
                logger.error(f"LinkedIn analyzer failed: {e}")
                st.error(f"Could not optimize profile: {str(e)}")

# Display reports
latest = get_latest_linkedin_analysis(user["id"])

if latest:
    results = latest["suggestions"]
    
    st.write("---")
    st.subheader("📊 Branding & Visibility Diagnostics")
    
    col_g, col_met = st.columns([1, 2])
    
    with col_g:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Score gauge
        score = results.get("recruiter_visibility_score", 0)
        fig = create_gauge_chart(score, "Recruiter SEO Score", "#8b5cf6")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_met:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("⚡ Breakdown Assessment")
        m_c1, m_c2 = st.columns(2)
        m_c1.metric("Headline Keyword Search Index", f"{results.get('headline_score', 0)} / 100")
        m_c1.metric("About Summary Flow Score", f"{results.get('about_score', 0)} / 100")
        m_c2.metric("Skills Formatting Rating", f"{results.get('skills_score', 0)} / 100")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Suggested Headlines
    st.subheader("📝 Optimized Headline Alternatives")
    st.write("Copy one of these SEO-friendly headlines to capture search algorithms:")
    h_opts = results.get("headline_suggestions", [])
    for opt in h_opts:
        st.info(f"💡 `{opt}`")
        
    # About and Networking
    st.subheader("💡 Summary Adjustments & Networking Timeline")
    col_about, col_net = st.columns(2)
    
    with col_about:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **About Section Improvements:**")
        abouts = results.get("about_suggestions", [])
        for ab in abouts:
            st.write(f"- {ab}")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_net:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **Network Expansion Actions:**")
        nets = results.get("network_growth_plan", [])
        for nt in nets:
            st.write(f"- {nt}")
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("Input profile summary parameters above to compute personal branding audits.")

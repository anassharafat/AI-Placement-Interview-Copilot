import streamlit as st
from database.database import get_default_user, save_github_analysis, get_latest_github_analysis, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart, create_languages_pie
from agents.github_agent import GithubAgent

st.set_page_config(page_title="GitHub Analyzer - Placement Copilot", page_icon="💻", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("GithubPage")

user = get_default_user()
if not user:
    st.error("No defaults found. Configure candidate profile on landing page first.")
    st.stop()

st.markdown('<h1 class="gradient-header">💻 GitHub Portfolio Analyzer</h1>', unsafe_allow_html=True)
st.write("Examine your public coding repositories. Evaluate project architectures, commit patterns, language selections, and README documentation quality.")

# Retrieve latest DB records
latest = get_latest_github_analysis(user["id"])
default_uname = latest["username"] if latest else ""

# Input username
username_input = st.text_input("Enter GitHub Username:", value=default_uname, placeholder="e.g. torvalds")

if st.button("Analyze GitHub Portfolio"):
    if not username_input.strip():
        st.error("Please enter a valid GitHub username to check.")
    else:
        with st.spinner("Connecting to GitHub REST API and analyzing code structures..."):
            try:
                agent = GithubAgent(
                    api_key=st.session_state.api_key_gemini,
                    github_token=st.session_state.api_key_github
                )
                results = agent.analyze(username_input)
                
                # Save records
                save_github_analysis(
                    user["id"], 
                    username_input, 
                    results.get("repositories", []), 
                    results.get("overall_score", 0), 
                    results
                )
                
                log_analytics_event(user["id"], "github_analyze", {"username": username_input, "score": results.get("overall_score", 0)})
                st.success("GitHub audit complete!")
                st.rerun()
            except Exception as e:
                logger.error(f"GitHub analyzer failed: {e}")
                st.error(f"Failed to fetch or analyze repositories: {str(e)}")

# Render results
latest = get_latest_github_analysis(user["id"])

if latest:
    results = latest["recommendations"]  # contains the raw JSON output dict
    
    st.write("---")
    st.subheader(f"📊 Audit Results for `{latest['username']}`")
    
    d1, d2, d3 = st.columns([1, 1, 2])
    
    with d1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Score gauge
        score = latest.get("score", 0)
        fig = create_gauge_chart(score, "GitHub Portfolio Score", "#3b82f6")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with d2:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("⚙️ Quality Metrics")
        st.metric("Repository Quality", f"{results.get('repo_quality_score', 0)} / 100")
        st.metric("Commit Frequency Index", f"{results.get('commit_frequency_score', 0)} / 100")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with d3:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Language pie chart
        langs = results.get("languages_used", {})
        fig_pie = create_languages_pie(langs)
        st.plotly_chart(fig_pie, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Portfolio Gaps
    st.subheader("💡 Code Quality & README Improvements")
    
    col_recs, col_repos = st.columns([1, 1])
    
    with col_recs:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **Portfolio-wide Improvements:**")
        imps = results.get("improvements", [])
        for imp in imps:
            st.write(f"- {imp}")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_repos:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("📌 **Top Analyzed Repositories:**")
        repos = results.get("repositories", [])
        for r in repos[:3]:
            st.markdown(f"**`{r.get('name')}`** (★ {r.get('stars', 0)})")
            st.write(f"- Language: `{', '.join(r.get('languages', ['Text']))}`")
            st.write(f"- README Quality: `{r.get('readme_quality_score', 0)}/100`")
            tips = r.get("refactoring_tips", [])
            if tips:
                st.write(f"- Suggestion: *{tips[0]}*")
            st.write("---")
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No GitHub accounts audited yet. Input your public handle above to analyze your repositories.")

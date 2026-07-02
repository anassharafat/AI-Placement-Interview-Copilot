import streamlit as st
import json
from database.database import (
    get_default_user, 
    get_latest_resume, 
    get_latest_github_analysis, 
    get_latest_linkedin_analysis,
    get_latest_leetcode_profile,
    get_interviews,
    get_ats_scans,
    log_analytics_event
)
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_trend_chart, create_leetcode_bar
from utils.export import (
    generate_pdf_report, 
    generate_excel_report, 
    generate_json_report, 
    generate_markdown_report
)
from agents.analytics_agent import AnalyticsAgent

st.set_page_config(page_title="Analytics - Placement Copilot", page_icon="📈", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("AnalyticsPage")

user = get_default_user()
if not user:
    st.error("No default candidate profile found.")
    st.stop()

st.markdown('<h1 class="gradient-header">📈 Performance Analytics & Export Hub</h1>', unsafe_allow_html=True)
st.write("Review your historical improvement trends across all modules and export unified placement readiness reports.")

# 1. Fetch Analytics data
with st.spinner("Aggregating historical metrics..."):
    try:
        a_agent = AnalyticsAgent()
        stats = a_agent.get_progress_dashboard(user["id"])
    except Exception as e:
        logger.error(f"Failed to compile analytics: {e}")
        stats = {}

if stats:
    st.subheader("📊 Improvement Trends Over Time")
    
    tr1, tr2 = st.columns(2)
    
    with tr1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # ATS Scans trend
        ats = stats.get("ats_scans", {})
        fig1 = create_trend_chart(ats.get("dates", []), ats.get("scores", []), "ATS Match Score Progression")
        st.plotly_chart(fig1, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tr2:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Interviews trend
        iv = stats.get("interviews", {})
        fig2 = create_trend_chart(iv.get("dates", []), iv.get("scores", []), "Mock Interview Grading Trend")
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# 2. Package data structure for exporters
resume = get_latest_resume(user["id"])
github = get_latest_github_analysis(user["id"])
linkedin = get_latest_linkedin_analysis(user["id"])
leetcode = get_latest_leetcode_profile(user["id"])
interviews = get_interviews(user["id"])
ats_list = get_ats_scans(user["id"])

report_payload = {
    "profile": {
        "name": user["name"],
        "email": user["email"],
        "target_role": user["target_role"],
        "target_company": user["target_company"]
    },
    "resume": resume["parsed_json"] if resume else {},
    "ats": ats_list[0]["score_details"] if ats_list else {},
    "github": github["recommendations"] if github else {},
    "linkedin": linkedin["suggestions"] if linkedin else {},
    "leetcode": leetcode["roadmap"] if leetcode else {},
    "interview": interviews[0]["feedback"] if interviews else {}
}

st.write("---")

# 3. Export panel
st.subheader("📥 Export unified placement Report")
st.write("Download your entire readiness assessment dataset in your preferred format:")

exp1, exp2, exp3, exp4 = st.columns(4)

with exp1:
    st.markdown('<div class="premium-card" style="text-align: center;">', unsafe_allow_html=True)
    st.markdown("### 📄 PDF Report")
    st.write("Export a premium print-ready PDF placement score report.")
    
    try:
        pdf_bytes = generate_pdf_report(report_payload)
        st.download_button(
            "Download PDF",
            data=pdf_bytes,
            file_name="placement_report.pdf",
            mime="application/pdf",
            on_click=lambda: log_analytics_event(user["id"], "export_report", {"format": "pdf"})
        )
    except Exception as e:
        st.error("Failed to compile PDF.")
        logger.error(f"PDF export failure: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

with exp2:
    st.markdown('<div class="premium-card" style="text-align: center;">', unsafe_allow_html=True)
    st.markdown("### 📊 Excel Sheet")
    st.write("Download historical metric tables mapped onto spreadsheet tabs.")
    
    try:
        excel_bytes = generate_excel_report(report_payload)
        st.download_button(
            "Download Excel",
            data=excel_bytes,
            file_name="placement_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            on_click=lambda: log_analytics_event(user["id"], "export_report", {"format": "excel"})
        )
    except Exception as e:
        st.error("Failed to compile Excel.")
        logger.error(f"Excel export failure: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

with exp3:
    st.markdown('<div class="premium-card" style="text-align: center;">', unsafe_allow_html=True)
    st.markdown("### 📝 Markdown")
    st.write("Download clean text-formatted summary files ready for documentation.")
    
    try:
        md_text = generate_markdown_report(report_payload)
        st.download_button(
            "Download Markdown",
            data=md_text,
            file_name="placement_report.md",
            mime="text/markdown",
            on_click=lambda: log_analytics_event(user["id"], "export_report", {"format": "markdown"})
        )
    except Exception as e:
        st.error("Failed to compile Markdown.")
        logger.error(f"MD export failure: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

with exp4:
    st.markdown('<div class="premium-card" style="text-align: center;">', unsafe_allow_html=True)
    st.markdown("### ⚙️ JSON Data")
    st.write("Download raw JSON payloads for API ingestion configurations.")
    
    try:
        json_str = generate_json_report(report_payload)
        st.download_button(
            "Download JSON",
            data=json_str,
            file_name="placement_report.json",
            mime="application/json",
            on_click=lambda: log_analytics_event(user["id"], "export_report", {"format": "json"})
        )
    except Exception as e:
        st.error("Failed to compile JSON.")
        logger.error(f"JSON export failure: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

import streamlit as st
from database.database import get_default_user, save_roadmap, get_roadmaps, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_timeline_chart
from agents.roadmap_agent import RoadmapAgent

st.set_page_config(page_title="Career Roadmap - Placement Copilot", page_icon="🛣️", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("RoadmapPage")

user = get_default_user()
if not user:
    st.error("No defaults found.")
    st.stop()

st.markdown('<h1 class="gradient-header">🛣️ Placement Milestone Timeline Roadmap</h1>', unsafe_allow_html=True)
st.write("Generate interactive timeline schedules for engineering placements tailored to interview loops at top firms.")

# Settings panel
st.markdown('<div class="premium-card">', unsafe_allow_html=True)
st.subheader("⚙️ Generate Company Prep roadmap")
with st.form("roadmap_form"):
    col1, col2 = st.columns(2)
    company = col1.selectbox("Target Firm:", ["Google", "Microsoft", "Amazon", "Meta", "OpenAI", "Anthropic", "Apple", "Netflix"])
    duration = col2.selectbox("Prep Schedule Duration:", ["30 Days", "60 Days", "90 Days", "180 Days"])
    
    submit_btn = st.form_submit_button("Formulate Custom Roadmap")
    
    if submit_btn:
        days = int(duration.split()[0])
        with st.spinner(f"Formulating {duration} milestones schedule for {company}..."):
            try:
                agent = RoadmapAgent(api_key=st.session_state.api_key_gemini)
                roadmap_data = agent.generate_roadmap(company, user["target_role"], days)
                
                # Save record
                save_roadmap(user["id"], company, duration, roadmap_data)
                log_analytics_event(user["id"], "generate_roadmap", {"company": company, "duration": duration})
                st.success("Milestone schedule formulated!")
                st.rerun()
            except Exception as e:
                logger.error(f"Roadmap generator faulted: {e}")
                st.error(f"Could not build timeline: {str(e)}")
st.markdown('</div>', unsafe_allow_html=True)

# Render logs
roadmaps = get_roadmaps(user["id"])

if roadmaps:
    latest = roadmaps[0]
    data = latest["roadmap_data"]
    
    st.write("---")
    st.subheader(f"📊 Preparation Plan: {latest['company']} ({latest['duration']})")
    
    # Render Plotly Gantt roadmap timeline
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    fig = create_timeline_chart(data.get("phases", []))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Detailed phases cards
    st.subheader("🏁 Detailed Phase Checkpoints")
    
    phases = data.get("phases", [])
    for idx, phase in enumerate(phases):
        # Premium styled timeline container class override
        st.markdown(f"""
        <div class="timeline-card">
            <span class="timeline-time">{phase.get('duration', 'Phase')}</span>
            <h4 class="timeline-title">Checkpoint {idx+1}: {phase.get('phase_name', '')}</h4>
            <div class="timeline-content">
                <strong>Target Study Skills:</strong> {", ".join(phase.get('topics', []))}<br>
                <strong>Recommended Study Resources:</strong> {", ".join(phase.get('resources', []))}
            </div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("No timeline calendars created yet. Choose a company above and tap 'Formulate' to start.")

import streamlit as st
from database.database import get_default_user, save_leetcode_profile, get_latest_leetcode_profile, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_leetcode_bar
from agents.leetcode_agent import LeetcodeAgent

st.set_page_config(page_title="LeetCode Coach - Placement Copilot", page_icon="🧩", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("LeetcodePage")

user = get_default_user()
if not user:
    st.error("No default profile found.")
    st.stop()

st.markdown('<h1 class="gradient-header">🧩 Adaptive LeetCode DSA Coach</h1>', unsafe_allow_html=True)
st.write("Track your LeetCode solved counts, list your weak/strong DSA topics, and generate targeted study roadmaps and question recommendations.")

# Retrieve latest profile
latest = get_latest_leetcode_profile(user["id"])

# Config panel
st.markdown('<div class="premium-card">', unsafe_allow_html=True)
st.subheader("⚙️ Configure your Coding Profile")
with st.form("leetcode_form"):
    c1, c2 = st.columns(2)
    strong_in = c1.text_input("Strong Topics (comma-separated):", value=", ".join(latest["strong_topics"]) if latest else "Arrays, Hash Tables, Two Pointers")
    weak_in = c2.text_input("Weak Topics (comma-separated):", value=", ".join(latest["weak_topics"]) if latest else "Dynamic Programming, Graphs, Trees")
    
    st.write("**Questions Solved:**")
    sc1, sc2, sc3 = st.columns(3)
    easy_val = sc1.number_input("Easy Solved", min_value=0, value=latest["questions_solved"].get("Easy", 15) if latest else 15)
    med_val = sc2.number_input("Medium Solved", min_value=0, value=latest["questions_solved"].get("Medium", 8) if latest else 8)
    hard_val = sc3.number_input("Hard Solved", min_value=0, value=latest["questions_solved"].get("Hard", 1) if latest else 1)
    
    submit_btn = st.form_submit_button("Generate Coding Coach Plan")
    
    if submit_btn:
        with st.spinner("Formulating coding path metrics..."):
            try:
                strong_topics = [s.strip() for s in strong_in.split(",") if s.strip()]
                weak_topics = [w.strip() for w in weak_in.split(",") if w.strip()]
                solved_counts = {"Easy": int(easy_val), "Medium": int(med_val), "Hard": int(hard_val)}
                
                agent = LeetcodeAgent(api_key=st.session_state.api_key_gemini)
                results = agent.generate_coach_plan(strong_topics, weak_topics, solved_counts)
                
                # Save to database
                save_leetcode_profile(
                    user["id"],
                    results.get("weak_topics", []),
                    results.get("strong_topics", []),
                    results.get("questions_solved", {}),
                    results
                )
                
                log_analytics_event(user["id"], "update_leetcode", {"total_solved": sum(solved_counts.values())})
                st.success("Coding preparation plan updated successfully!")
                st.rerun()
            except Exception as e:
                logger.error(f"LeetCode coach failure: {e}")
                st.error(f"Could not build coach plan: {str(e)}")
st.markdown('</div>', unsafe_allow_html=True)

# Render logs
latest = get_latest_leetcode_profile(user["id"])

if latest:
    plan = latest["roadmap"]  # Contains complete JSON
    
    st.write("---")
    st.subheader("📊 Coding Portfolio Diagnostics")
    
    res1, res2 = st.columns([1, 2])
    
    with res1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        # Render category solved bars
        fig = create_leetcode_bar(latest["questions_solved"])
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with res2:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("💡 Coach Target Level")
        st.metric("Target Study Category", f"Level: {plan.get('recommended_difficulty', 'Medium')}")
        st.write(f"**Identified Weak Topics to build:** {', '.join(latest['weak_topics'])}")
        st.write(f"**Verified Strengths to maintain:** {', '.join(latest['strong_topics'])}")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Recommendations & Questions
    st.subheader("📚 Daily Challenges & Study Roadmaps")
    col_q, col_road = st.columns(2)
    
    with col_q:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("🎯 **Recommended Coding Tasks:**")
        qs = plan.get("daily_questions", [])
        for q in qs:
            st.markdown(f"- **[{q.get('title')}]({q.get('link')})** | Topic: `{q.get('topic')}`")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_road:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("🎯 **Target Study Schedule:**")
        steps = plan.get("preparation_roadmap", [])
        for step in steps:
            st.write(f"📍 {step}")
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No coding profiles configured. Fill in your solved questions stats above to calculate study tracks.")

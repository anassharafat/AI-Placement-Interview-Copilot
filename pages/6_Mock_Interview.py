import streamlit as st
import urllib.parse
from database.database import get_default_user, get_latest_resume, save_interview, get_interviews, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from utils.charts import create_gauge_chart
from agents.interview_agent import InterviewAgent

st.set_page_config(page_title="Mock Interview - Placement Copilot", page_icon="🎙️", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("MockInterviewPage")

user = get_default_user()
if not user:
    st.error("No default candidate profile found.")
    st.stop()

st.markdown('<h1 class="gradient-header">🎙️ Interactive AI Mock Interview</h1>', unsafe_allow_html=True)
st.write("Simulate live job interviews with an AI Recruiter. Practice HR, Technical, or Behavioral scenarios and get communication metrics.")

resume = get_latest_resume(user["id"])
resume_text = resume["raw_text"] if resume else ""

# 1. State Handlers
if "mock_dialogue" not in st.session_state:
    st.session_state.mock_dialogue = []
if "current_question" not in st.session_state:
    st.session_state.current_question = ""
if "interview_active" not in st.session_state:
    st.session_state.interview_active = False
if "grading_report" not in st.session_state:
    st.session_state.grading_report = None

# 2. Config Form
if not st.session_state.interview_active:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.subheader("⚙️ Set Up Interview Room")
    itype = st.selectbox("Select Interview Focus:", ["Technical", "Behavioral", "HR"])
    voice_support = st.checkbox("🎙️ Enable Voice Output (Read Questions Out Loud)", value=True)
    
    if st.button("Start Mock Session"):
        st.session_state.mock_dialogue = []
        st.session_state.interview_active = True
        st.session_state.interview_type = itype
        st.session_state.grading_report = None
        
        # Pull first question
        agent = InterviewAgent(api_key=st.session_state.api_key_gemini)
        first_q = agent.generate_next_question(
            itype, 
            [], 
            resume_text, 
            user["target_role"], 
            user["target_company"]
        )
        st.session_state.current_question = first_q
        st.session_state.mock_dialogue.append({"speaker": "Interviewer", "message": first_q})
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
else:
    # Render active room
    st.write(f"Active Room: **{st.session_state.interview_type} Interview** for {user['target_role']} at {user['target_company']}")
    
    # Text-to-Speech injection hack for voice output
    if st.session_state.current_question:
        # Simple audio injection using Google Translate TTS API (compliant browser audio)
        q_url = urllib.parse.quote(st.session_state.current_question)
        audio_html = f"""
        <audio autoplay src="https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=en&q={q_url}"></audio>
        """
        st.markdown(audio_html, unsafe_allow_html=True)

    # Chat dialog wrapper
    st.subheader("💬 Interview Chat Log")
    for chat in st.session_state.mock_dialogue:
        if chat["speaker"] == "Interviewer":
            st.markdown(f"🤖 **Interviewer:** *{chat['message']}*")
        else:
            st.markdown(f"👤 **You:** {chat['message']}")
            
    st.write("---")
    
    # Input response
    candidate_answer = st.text_area("Your Response:", key="candidate_answer_input", height=100)
    
    col_act1, col_act2 = st.columns(2)
    
    if col_act1.button("Submit Response"):
        if not candidate_answer.strip():
            st.error("Please draft your answer before submitting.")
        else:
            # Append answer to chat logs
            st.session_state.mock_dialogue.append({"speaker": "Candidate", "message": candidate_answer})
            
            # Fetch next question
            agent = InterviewAgent(api_key=st.session_state.api_key_gemini)
            next_q = agent.generate_next_question(
                st.session_state.interview_type,
                st.session_state.mock_dialogue,
                resume_text,
                user["target_role"],
                user["target_company"]
            )
            
            st.session_state.current_question = next_q
            st.session_state.mock_dialogue.append({"speaker": "Interviewer", "message": next_q})
            st.rerun()
            
    if col_act2.button("🏁 Finish & Grade Interview"):
        with st.spinner("Grading interview transcript based on recruiter metrics..."):
            try:
                agent = InterviewAgent(api_key=st.session_state.api_key_gemini)
                report = agent.grade_interview(st.session_state.interview_type, st.session_state.mock_dialogue)
                
                # Save details
                save_interview(
                    user["id"],
                    st.session_state.interview_type,
                    "Completed",
                    report.get("overall_score", 0),
                    report,
                    st.session_state.mock_dialogue
                )
                
                st.session_state.grading_report = report
                st.session_state.interview_active = False
                log_analytics_event(user["id"], "complete_interview", {"score": report.get("overall_score", 0)})
                st.success("Session graded successfully!")
                st.rerun()
            except Exception as e:
                logger.error(f"Interview grading failed: {e}")
                st.error(f"Failed to grade interview: {str(e)}")

# 3. Render grading reports if available
if st.session_state.grading_report:
    report = st.session_state.grading_report
    
    st.write("---")
    st.subheader("📊 Interview Performance Report Card")
    
    gr1, gr2 = st.columns([1, 2])
    
    with gr1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        fig = create_gauge_chart(report.get("overall_score", 0), "Overall Interview Score", "#eab308")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with gr2:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("🗣️ Delivery Metrics")
        st.metric("Communication Clarity", f"{report.get('communication_rating', 0)} / 10")
        st.metric("Confidence / Speed Index", f"{report.get('confidence_rating', 0)} / 10")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Highlights & Gaps
    st.subheader("💡 Strengths & Structural Feedback")
    col_str, col_fb = st.columns(2)
    
    with col_str:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("✅ **Strong Points:**")
        strs = report.get("strong_points", [])
        for s in strs:
            st.write(f"- {s}")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_fb:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.write("❌ **Areas for Improvement:**")
        fbs = report.get("feedback", [])
        for f in fbs:
            st.write(f"- {f}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Detailed answers suggestions
    st.subheader("🧠 Question-by-Question suggested Answers")
    answers = report.get("suggested_answers", [])
    for idx, ans in enumerate(answers):
        with st.expander(f"Q{idx+1}: {ans.get('question', 'Question')}"):
            st.markdown(f"**Your Answer:** *{ans.get('your_answer', '')}*")
            st.success(f"**AI Suggested Star Structure:** {ans.get('ideal_answer', '')}")
else:
    # If not active and no current report, render history
    past_ivs = get_interviews(user["id"])
    if past_ivs and not st.session_state.interview_active:
        st.write("---")
        st.subheader("📚 Historical Sessions")
        for iv in past_ivs[:3]:
            st.markdown(f"📅 **{iv['created_at'][:16]}** | Type: `{iv['interview_type']}` | Score: **{iv['overall_score']}/100**")
            st.write("---")

import streamlit as st
import os
from database.database import get_default_user, get_latest_resume, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from agents.career_agent import CareerAgent

logger = get_logger("ChatbotLauncher")

def show_chatbot_interface():
    """Generates the interactive Streamlit chatbot page layout."""
    user = get_default_user()
    if not user:
        st.error("No default candidate profile found in SQLite. Define one on the landing page first.")
        st.stop()
        
    st.markdown('<h1 class="gradient-header">💬 AI Career Chatbot</h1>', unsafe_allow_html=True)
    st.write("Consult our AI Career Coach about resume reviews, specific technical questions, DSA tips, or behavioral interview strategies.")
    
    resume = get_latest_resume(user["id"])
    resume_context = resume["raw_text"] if resume else ""
    
    # Initialize session state message history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        
    # Container for scroll logs
    for msg in st.session_state.chat_history:
        role_tag = "👤 Candidate" if msg["role"] == "user" else "🤖 Copilot"
        st.markdown(f"**{role_tag}:** {msg['content']}")
        
    st.write("---")
    
    # Prompt input
    with st.form("chat_form", clear_on_submit=True):
        user_msg = st.text_input("Ask your placement question here:", placeholder="e.g. How can I explain dynamic programming in a coding interview?")
        submit_btn = st.form_submit_button("Send Question")
        
        if submit_btn:
            if not user_msg.strip():
                st.warning("Please type a message before sending.")
            else:
                # Add candidate query to active logs
                st.session_state.chat_history.append({"role": "user", "content": user_msg})
                
                with st.spinner("AI Counselor analyzing details..."):
                    try:
                        agent = CareerAgent(api_key=st.session_state.api_key_gemini)
                        # We send history excluding the current query to keep chat structure
                        reply = agent.chat(user_msg, st.session_state.chat_history[:-1], resume_context)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                        
                        log_analytics_event(user["id"], "chat_message", {"question_length": len(user_msg)})
                    except Exception as e:
                        logger.error(f"Chat error: {e}")
                        st.error(f"AI Chat failed: {str(e)}")
                st.rerun()

if __name__ == "__main__":
    st.set_page_config(page_title="AI Career Chatbot - Placement Copilot", page_icon="💬", layout="wide")
    inject_custom_css()
    show_chatbot_interface()

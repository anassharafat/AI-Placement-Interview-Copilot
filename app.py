import streamlit as st
import os
import threading

# Set page config as the very first Streamlit call
st.set_page_config(
    page_title="AI Placement & Interview Copilot",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

from database.database import init_db, get_default_user, update_user_profile, get_settings, save_settings, log_analytics_event
from utils.helpers import inject_custom_css, get_logger
from mcp.server import start_mcp_server
import google.generativeai as genai

logger = get_logger("AppEntry")

# 1. Initialize SQLite Database Tables
try:
    init_db()
except Exception as e:
    logger.error(f"Failed to initialize SQLite: {e}")

# Start Model Context Protocol server in background thread using module-level global lock
if "MCP_STARTED_GLOBAL" not in globals():
    globals()["MCP_STARTED_GLOBAL"] = True
    try:
        mcp_thread = threading.Thread(target=start_mcp_server, kwargs={"port": 8000}, daemon=True)
        mcp_thread.start()
        logger.info("FastAPI MCP server started concurrently in background thread.")
    except Exception as e:
        logger.error(f"Failed to boot FastAPI MCP thread: {e}")

# 2. Setup Default Session States
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "api_key_configured" not in st.session_state:
    st.session_state.api_key_configured = False
if "user_profile" not in st.session_state:
    st.session_state.user_profile = None
if "current_user_id" not in st.session_state:
    st.session_state.current_user_id = None

from utils.auth import hash_password, verify_password, check_auth
from database.database import register_user, get_user_by_email, update_user_password

# Enforce Sign In views if not authenticated
if not st.session_state.authenticated:
    st.markdown('<h1 class="gradient-header" style="text-align:center;">🎓 Placement Copilot Access</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center; color:#64748b;">Sign in or create an account to start your placements preparation pipeline.</p>', unsafe_allow_html=True)
    
    st.write("")
    
    tab_login, tab_signup, tab_forgot = st.tabs(["🔑 Sign In", "📝 Create Account", "❓ Forgot Password"])
    
    with tab_login:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("Sign In to your workspace")
        with st.form("login_form"):
            l_email = st.text_input("Email Address")
            l_password = st.text_input("Password", type="password")
            l_submit = st.form_submit_button("Sign In", use_container_width=True)
            
            if l_submit:
                if not l_email or not l_password:
                    st.error("Please fill in all details.")
                else:
                    user_data = get_user_by_email(l_email)
                    if user_data and verify_password(l_password, user_data["password_hash"]):
                        st.session_state.authenticated = True
                        st.session_state.user_profile = user_data
                        st.session_state.current_user_id = user_data["id"]
                        
                        # Load keys from settings
                        settings_data = get_settings(user_data["id"])
                        if settings_data:
                            st.session_state.api_key_gemini = settings_data["api_key_gemini"] or ""
                            st.session_state.api_key_github = settings_data["api_key_github"] or ""
                            if settings_data["api_key_gemini"]:
                                os.environ["GEMINI_API_KEY"] = settings_data["api_key_gemini"]
                                genai.configure(api_key=settings_data["api_key_gemini"])
                                st.session_state.api_key_configured = True
                            if settings_data["api_key_github"]:
                                os.environ["GITHUB_TOKEN"] = settings_data["api_key_github"]
                                
                        log_analytics_event(user_data["id"], "login", {"email": l_email})
                        st.success(f"Welcome, {user_data['name']}!")
                        st.switch_page("pages/1_Dashboard.py")
                        st.stop()
                    else:
                        st.error("Invalid email address or password credentials.")
        st.markdown('<p style="font-size:12px;color:#64748b;margin-top:10px;">💡 Try logging in with the default account: <code>candidate@placementcopilot.ai</code> / <code>Password123</code></p>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_signup:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("Create new placement profile")
        with st.form("signup_form"):
            s_name = st.text_input("Full Name")
            s_email = st.text_input("Email Address")
            s_password = st.text_input("Password", type="password")
            
            s_question = st.selectbox("Select security recovery question:", [
                "What is your favorite color?",
                "What is your pet's name?",
                "What city were you born in?",
                "What was the name of your first school?"
            ])
            s_answer = st.text_input("Security Answer")
            
            s_submit = st.form_submit_button("Register Profile", use_container_width=True)
            
            if s_submit:
                if not s_name or not s_email or not s_password or not s_answer:
                    st.error("Please complete all profile creation fields.")
                else:
                    pw_hash = hash_password(s_password)
                    registered = register_user(s_name, s_email, pw_hash, s_question, s_answer)
                    if registered:
                        st.success("Registration complete! You can now sign in using the login tab.")
                    else:
                        st.error("This email address is already registered.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with tab_forgot:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("Recover Password Credentials")
        
        if "recovery_step" not in st.session_state:
            st.session_state.recovery_step = 1
        if "recovery_email" not in st.session_state:
            st.session_state.recovery_email = ""
            
        if st.session_state.recovery_step == 1:
            with st.form("recovery_step_1"):
                r_email = st.text_input("Enter your account Email Address:")
                r_next = st.form_submit_button("Fetch Security Question", use_container_width=True)
                
                if r_next:
                    user_data = get_user_by_email(r_email)
                    if user_data:
                        st.session_state.recovery_email = r_email
                        st.session_state.recovery_question = user_data["security_question"]
                        st.session_state.recovery_step = 2
                        st.rerun()
                    else:
                        st.error("This email is not registered in our records.")
                        
        elif st.session_state.recovery_step == 2:
            st.info(f"Question: **{st.session_state.get('recovery_question', '')}**")
            with st.form("recovery_step_2"):
                r_ans = st.text_input("Your Recovery Answer:")
                r_new_pw = st.text_input("Input New Password:", type="password")
                r_submit = st.form_submit_button("Reset Password Credentials", use_container_width=True)
                
                if r_submit:
                    user_data = get_user_by_email(st.session_state.recovery_email)
                    if user_data and user_data["security_answer"].lower().strip() == r_ans.lower().strip():
                        new_hash = hash_password(r_new_pw)
                        update_user_password(st.session_state.recovery_email, new_hash)
                        st.session_state.recovery_step = 1
                        st.session_state.recovery_email = ""
                        st.success("Password reset successfully! Navigate to the login tab to sign in.")
                    else:
                        st.error("Incorrect recovery answer matched.")
            if st.button("Back to Step 1"):
                st.session_state.recovery_step = 1
                st.session_state.recovery_email = ""
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.stop()

# Ensure user_profile loads if authenticated from subpages
if st.session_state.authenticated and st.session_state.user_profile is None:
    st.session_state.user_profile = get_default_user()
    st.session_state.current_user_id = st.session_state.user_profile["id"]

# Load keys from settings
settings = get_settings(st.session_state.current_user_id)
if settings:
    if "api_key_gemini" not in st.session_state:
        st.session_state.api_key_gemini = settings["api_key_gemini"] or os.getenv("GEMINI_API_KEY", "")
    if "api_key_github" not in st.session_state:
        st.session_state.api_key_github = settings["api_key_github"] or os.getenv("GITHUB_TOKEN", "")
else:
    if "api_key_gemini" not in st.session_state:
        st.session_state.api_key_gemini = os.getenv("GEMINI_API_KEY", "")
    if "api_key_github" not in st.session_state:
        st.session_state.api_key_github = os.getenv("GITHUB_TOKEN", "")

# Sync keys with environment
if st.session_state.api_key_gemini:
    os.environ["GEMINI_API_KEY"] = st.session_state.api_key_gemini
    genai.configure(api_key=st.session_state.api_key_gemini)
    st.session_state.api_key_configured = True
if st.session_state.api_key_github:
    os.environ["GITHUB_TOKEN"] = st.session_state.api_key_github

# 3. Inject CSS Aesthetics
inject_custom_css()

# 4. Sidebar configurations
with st.sidebar:
    st.image("https://img.icons8.com/color/120/graduation-cap.png", width=70)
    st.markdown('<h2 class="gradient-header" style="margin-top:0px;">Placement Copilot</h2>', unsafe_allow_html=True)
    st.write("---")
    
    st.subheader("🔑 API Configurations")
    gemini_key = st.text_input(
        "Google Gemini API Key", 
        value=st.session_state.api_key_gemini,
        type="password",
        help="Required to run AI analyses. Get one at Google AI Studio."
    )
    github_key = st.text_input(
        "GitHub Access Token", 
        value=st.session_state.api_key_github,
        type="password",
        help="Optional. Avoids rate limiting for GitHub username parsing."
    )
    
    if st.button("Save API Keys"):
        st.session_state.api_key_gemini = gemini_key
        st.session_state.api_key_github = github_key
        os.environ["GEMINI_API_KEY"] = gemini_key
        os.environ["GITHUB_TOKEN"] = github_key
        
        # Save to DB
        save_settings(st.session_state.current_user_id, 1, gemini_key, github_key)
        st.session_state.api_key_configured = bool(gemini_key)
        
        log_analytics_event(st.session_state.current_user_id, "save_settings", {"keys_updated": True})
        st.success("Credentials saved!")
        st.rerun()

    if st.button("🚪 Sign Out", key="sidebar_logout_btn_home", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user_profile = None
        st.session_state.current_user_id = None
        st.success("Signed out successfully!")
        st.rerun()

    st.write("---")
    st.markdown("Developed with Google Gemini, LangGraph & Streamlit.")

# 5. Main landing page layout
st.markdown('<h1 class="gradient-header">🎓 AI Placement & Interview Copilot</h1>', unsafe_allow_html=True)
st.markdown(
    "Welcome to the ultimate preparation hub for technical placements. "
    "Use our multi-agent system to analyze your resume, optimize ATS scoring, inspect your repositories, practice mock interviews, and build roadmaps."
)

st.write("---")

# Quick Profile Editor
profile = st.session_state.user_profile
if profile:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="premium-card">', unsafe_allow_html=True)
        st.subheader("👤 Candidate Profile Settings")
        with st.form("profile_form"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full Name", value=profile["name"])
            email = c2.text_input("Email", value=profile["email"])
            
            c3, c4 = st.columns(2)
            role = c3.text_input("Target Role", value=profile["target_role"])
            company = c4.text_input("Target Company", value=profile["target_company"])
            
            submit_profile = st.form_submit_button("Update Placement Target")
            
            if submit_profile:
                update_user_profile(profile["id"], name, email, role, company)
                st.session_state.user_profile = get_default_user()
                log_analytics_event(profile["id"], "update_profile", {"role": role, "company": company})
                st.success("Target profile updated!")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col2:
        st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
        st.subheader("💡 App Walkthrough")
        st.markdown("""
        **How to prepare:**
        1. **Resume Analyzer**: Upload your resume to fix sections, vocabulary, and grammar.
        2. **ATS Checker**: Match your resume keywords directly against your dream job specs.
        3. **GitHub Auditor**: Enter your username to check repo qualities and commit loops.
        4. **Mock Interview**: Take interactive technical and behavioral interviews with speech tips.
        5. **Career Roadmap**: Map out your custom 90-day plan for FAANG firms.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

# Grid Layout of Features
st.subheader("🛠️ Explore Placement Modules")

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 📄 Resume Analyzer")
    st.write("Scan resume files, evaluate section grammar structure, improve action-verb counts, and download PDF reports.")
    st.markdown('</div>', unsafe_allow_html=True)

with m2:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 🎯 ATS Checker")
    st.write("Score your resume formatting, keywords, readability and alignment against target roles directly.")
    st.markdown('</div>', unsafe_allow_html=True)

with m3:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 💻 GitHub Portfolio Analyzer")
    st.write("Inspect public repository codes, README quality indices, language pie layouts, and pull star stats.")
    st.markdown('</div>', unsafe_allow_html=True)

m4, m5, m6 = st.columns(3)

with m4:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 🎙️ AI Mock Interview")
    st.write("Engage with an AI recruiter in technical, HR, and behavioral Q&As. Receive confidence feedback.")
    st.markdown('</div>', unsafe_allow_html=True)

with m5:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 🛣️ Career Roadmap")
    st.write("Generate interactive 30/60/90/180 days prep timeline schedules matching Big Tech selection models.")
    st.markdown('</div>', unsafe_allow_html=True)

with m6:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 📈 Analytics Dashboard")
    st.write("Inspect daily app usages, historical ATS changes, interview grades, and LeetCode study timelines.")
    st.markdown('</div>', unsafe_allow_html=True)

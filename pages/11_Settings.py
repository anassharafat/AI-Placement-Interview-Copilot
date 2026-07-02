import streamlit as st
import os
from database.database import (
    get_default_user, 
    get_settings, 
    save_settings, 
    get_db_connection,
    log_analytics_event
)
from utils.helpers import inject_custom_css, get_logger
from rag.vector_store import VectorDB

st.set_page_config(page_title="Settings - Placement Copilot", page_icon="⚙️", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
logger = get_logger("SettingsPage")

user = get_default_user()
if not user:
    st.error("No default candidate found.")
    st.stop()

st.markdown('<h1 class="gradient-header">⚙️ System Configurations & Admin Settings</h1>', unsafe_allow_html=True)
st.write("Manage your API tokens, database connections, and clear index configurations.")

# 1. API Configuration card
st.markdown('<div class="premium-card">', unsafe_allow_html=True)
st.subheader("🔑 Credential Manager")

settings = get_settings(user["id"])
current_gemini = settings["api_key_gemini"] if settings else ""
current_github = settings["api_key_github"] if settings else ""

with st.form("settings_api_form"):
    gemini_key = st.text_input("Google Gemini API Key:", value=current_gemini, type="password")
    github_key = st.text_input("GitHub Access Token:", value=current_github, type="password")
    
    save_btn = st.form_submit_button("Update Credentials")
    
    if save_btn:
        save_settings(user["id"], 1, gemini_key, github_key)
        st.session_state.api_key_gemini = gemini_key
        st.session_state.api_key_github = github_key
        os.environ["GEMINI_API_KEY"] = gemini_key
        os.environ["GITHUB_TOKEN"] = github_key
        
        log_analytics_event(user["id"], "update_credentials", {"status": "success"})
        st.success("API credentials saved and loaded in active system state!")
        st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

# 2. Database Stats Panel
st.subheader("📂 SQLite Storage Audit")

# Connect to database and retrieve rows sizes
try:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM resumes")
    res_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM ats_scans")
    ats_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM github_analyses")
    git_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM interviews")
    iv_count = cursor.fetchone()[0]
    
    conn.close()
except Exception as e:
    res_count = ats_count = git_count = iv_count = 0
    logger.error(f"Failed to fetch DB row statistics: {e}")

st.markdown('<div class="premium-card">', unsafe_allow_html=True)
st.write("Current stored statistics inside SQLite tables:")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Resumes Uploaded", f"{res_count} records")
col2.metric("ATS Scans", f"{ats_count} records")
col3.metric("GitHub Audits", f"{git_count} records")
col4.metric("Mock Interviews", f"{iv_count} records")
st.markdown('</div>', unsafe_allow_html=True)

# 3. Vector Database settings & Clear
st.subheader("🧹 System Maintenance")

col_act1, col_act2 = st.columns(2)

with col_act1:
    st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
    st.write("🧼 **Reset VDB Index:**")
    st.write("Clear all sentence embedding vectors from the local FAISS search index. This is irreversible.")
    
    if st.button("Reset Vector Database Index"):
        try:
            vdb = VectorDB()
            vdb.clear_database()
            log_analytics_event(user["id"], "reset_vector_db", {})
            st.success("FAISS vector database cleared successfully!")
        except Exception as e:
            st.error(f"Failed to clear FAISS index: {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)
    
with col_act2:
    st.markdown('<div class="premium-card" style="height: 100%;">', unsafe_allow_html=True)
    st.write("🧹 **Full Database Purge:**")
    st.write("Deletes all historical records from the SQLite placement database, reinitializing configuration mappings.")
    
    if st.button("Factory Reset Database"):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DROP TABLE IF EXISTS resumes")
            cursor.execute("DROP TABLE IF EXISTS ats_scans")
            cursor.execute("DROP TABLE IF EXISTS github_analyses")
            cursor.execute("DROP TABLE IF EXISTS linkedin_analyses")
            cursor.execute("DROP TABLE IF EXISTS leetcode_profiles")
            cursor.execute("DROP TABLE IF EXISTS interviews")
            cursor.execute("DROP TABLE IF EXISTS roadmaps")
            cursor.execute("DROP TABLE IF EXISTS settings")
            cursor.execute("DROP TABLE IF EXISTS analytics")
            cursor.execute("DROP TABLE IF EXISTS users")
            conn.commit()
            conn.close()
            
            # Re-initialize DB tables & seed
            from database.database import init_db
            init_db()
            st.success("SQLite placement tables purged and re-seeded. Refreshing application state...")
            st.rerun()
        except Exception as e:
            st.error(f"Database purge faulted: {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)

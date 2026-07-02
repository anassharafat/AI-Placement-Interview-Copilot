import sqlite3
import json
import os
from datetime import datetime
from config import DATABASE_PATH

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        target_role TEXT,
        target_company TEXT,
        password_hash TEXT,
        security_question TEXT,
        security_answer TEXT
    )
    """)
    
    # Table column migrations for backwards-compatibility
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN security_question TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN security_answer TEXT")
    except sqlite3.OperationalError:
        pass
        
    # Backfill default credentials for pre-existing candidates in local database
    cursor.execute("""
    UPDATE users 
    SET password_hash = '$2b$12$H5oxSzlvr1xFo3FJjo9xEuDGEvAneGBZ5TUIJQh9ljkZaYnSxhUCi',
        security_question = 'What is your favorite color?',
        security_answer = 'Blue'
    WHERE password_hash IS NULL OR password_hash = ''
    """)
    
    # 2. Resumes table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        raw_text TEXT NOT NULL,
        parsed_json TEXT,
        improved_markdown TEXT,
        file_name TEXT,
        version_label TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    try:
        cursor.execute("ALTER TABLE resumes ADD COLUMN file_name TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        cursor.execute("ALTER TABLE resumes ADD COLUMN version_label TEXT")
    except sqlite3.OperationalError:
        pass
    
    # 3. ATS Scans table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ats_scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        job_description TEXT,
        score_details_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 4. GitHub Analyses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS github_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT NOT NULL,
        repo_data_json TEXT,
        score INTEGER,
        recommendations_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 5. LinkedIn Analyses table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS linkedin_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        profile_url TEXT,
        headline TEXT,
        about TEXT,
        suggestions_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 6. LeetCode Profiles table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leetcode_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        weak_topics_json TEXT,
        strong_topics_json TEXT,
        questions_solved_json TEXT,
        roadmap_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 7. Interviews table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        interview_type TEXT,
        status TEXT,
        overall_score REAL,
        feedback_json TEXT,
        transcript_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 8. Roadmaps table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS roadmaps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        company TEXT,
        duration TEXT,
        roadmap_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 9. Settings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        dark_mode INTEGER DEFAULT 1,
        api_key_gemini TEXT,
        api_key_github TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 10. Analytics table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analytics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        event_type TEXT,
        event_details_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 11. Chat Sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT NOT NULL,
        is_pinned INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 12. Chat Messages table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
    )
    """)
    
    # 13. Predictions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        prediction_type TEXT NOT NULL,
        prediction_value_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 14. Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        doc_type TEXT NOT NULL,
        file_size_kb INTEGER,
        extracted_text TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 15. RAG Search History table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rag_search_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        query TEXT NOT NULL,
        results_count INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    # 16. RAG Chat History table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rag_chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        citations_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)
    
    conn.commit()
    
    # Seed default user if none exists
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO users (name, email, target_role, target_company, password_hash, security_question, security_answer)
        VALUES ('Demo Candidate', 'candidate@placementcopilot.ai', 'Software Engineer', 'Google', 
                '$2b$12$H5oxSzlvr1xFo3FJjo9xEuDGEvAneGBZ5TUIJQh9ljkZaYnSxhUCi', 'What is your favorite color?', 'Blue')
        """)
        user_id = cursor.lastrowid
        
        # Seed default settings
        cursor.execute("""
        INSERT INTO settings (user_id, dark_mode, api_key_gemini, api_key_github)
        VALUES (?, 1, '', '')
        """, (user_id,))
        
        conn.commit()
        
    conn.close()

# Auth CRUD Helper operations
def register_user(name, email, password_hash, security_question, security_answer):
    """Registers a new user and seeds their default settings."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO users (name, email, target_role, target_company, password_hash, security_question, security_answer)
        VALUES (?, ?, 'Software Engineer', 'Google', ?, ?, ?)
        """, (name, email, password_hash, security_question, security_answer))
        user_id = cursor.lastrowid
        
        cursor.execute("""
        INSERT INTO settings (user_id, dark_mode, api_key_gemini, api_key_github)
        VALUES (?, 1, '', '')
        """, (user_id,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_email(email):
    """Retrieves user row from database matching email."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_password(email, new_password_hash):
    """Updates user password hash."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password_hash = ? WHERE email = ?", (new_password_hash, email))
    conn.commit()
    conn.close()

# Helper CRUD operations
def get_default_user():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users ORDER BY id ASC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_profile(user_id, name, email, target_role, target_company):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE users
    SET name = ?, email = ?, target_role = ?, target_company = ?
    WHERE id = ?
    """, (name, email, target_role, target_company, user_id))
    conn.commit()
    conn.close()

def save_resume(user_id, raw_text, parsed_json, improved_markdown, file_name="resume.pdf", version_label=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if not version_label:
        cursor.execute("SELECT COUNT(*) FROM resumes WHERE user_id = ?", (user_id,))
        count = cursor.fetchone()[0]
        version_label = f"V{count + 1}"
    cursor.execute("""
    INSERT INTO resumes (user_id, raw_text, parsed_json, improved_markdown, file_name, version_label)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, raw_text, json.dumps(parsed_json), improved_markdown, file_name, version_label))
    conn.commit()
    conn.close()

def get_latest_resume(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        res = dict(row)
        res['parsed_json'] = json.loads(res['parsed_json']) if res['parsed_json'] else {}
        return res
    return None

def get_all_resumes(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['parsed_json'] = json.loads(r['parsed_json']) if r['parsed_json'] else {}
        result.append(r)
    return result

def save_ats_scan(user_id, job_description, score_details):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO ats_scans (user_id, job_description, score_details_json)
    VALUES (?, ?, ?)
    """, (user_id, job_description, json.dumps(score_details)))
    conn.commit()
    conn.close()

def get_ats_scans(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ats_scans WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['score_details'] = json.loads(r['score_details_json']) if r['score_details_json'] else {}
        result.append(r)
    return result

def save_github_analysis(user_id, username, repo_data, score, recommendations):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO github_analyses (user_id, username, repo_data_json, score, recommendations_json)
    VALUES (?, ?, ?, ?, ?)
    """, (user_id, username, json.dumps(repo_data), score, json.dumps(recommendations)))
    conn.commit()
    conn.close()

def get_latest_github_analysis(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM github_analyses WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        r = dict(row)
        r['repo_data'] = json.loads(r['repo_data_json']) if r['repo_data_json'] else {}
        r['recommendations'] = json.loads(r['recommendations_json']) if r['recommendations_json'] else {}
        return r
    return None

def get_all_github_analyses(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM github_analyses WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['repo_data'] = json.loads(r['repo_data_json']) if r['repo_data_json'] else []
        r['recommendations'] = json.loads(r['recommendations_json']) if r['recommendations_json'] else {}
        result.append(r)
    return result

def save_linkedin_analysis(user_id, profile_url, headline, about, suggestions):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO linkedin_analyses (user_id, profile_url, headline, about, suggestions_json)
    VALUES (?, ?, ?, ?, ?)
    """, (user_id, profile_url, headline, about, json.dumps(suggestions)))
    conn.commit()
    conn.close()

def get_latest_linkedin_analysis(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM linkedin_analyses WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        r = dict(row)
        r['suggestions'] = json.loads(r['suggestions_json']) if r['suggestions_json'] else {}
        return r
    return None

def get_all_linkedin_analyses(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM linkedin_analyses WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['suggestions'] = json.loads(r['suggestions_json']) if r['suggestions_json'] else {}
        result.append(r)
    return result

def save_leetcode_profile(user_id, weak_topics, strong_topics, questions_solved, roadmap):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO leetcode_profiles (user_id, weak_topics_json, strong_topics_json, questions_solved_json, roadmap_json)
    VALUES (?, ?, ?, ?, ?)
    """, (user_id, json.dumps(weak_topics), json.dumps(strong_topics), json.dumps(questions_solved), json.dumps(roadmap)))
    conn.commit()
    conn.close()

def get_latest_leetcode_profile(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leetcode_profiles WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        r = dict(row)
        r['weak_topics'] = json.loads(r['weak_topics_json']) if r['weak_topics_json'] else []
        r['strong_topics'] = json.loads(r['strong_topics_json']) if r['strong_topics_json'] else []
        r['questions_solved'] = json.loads(r['questions_solved_json']) if r['questions_solved_json'] else {}
        r['roadmap'] = json.loads(r['roadmap_json']) if r['roadmap_json'] else {}
        return r
    return None

def get_all_leetcode_profiles(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leetcode_profiles WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['weak_topics'] = json.loads(r['weak_topics_json']) if r['weak_topics_json'] else []
        r['strong_topics'] = json.loads(r['strong_topics_json']) if r['strong_topics_json'] else []
        r['questions_solved'] = json.loads(r['questions_solved_json']) if r['questions_solved_json'] else {}
        r['roadmap'] = json.loads(r['roadmap_json']) if r['roadmap_json'] else {}
        result.append(r)
    return result

def save_interview(user_id, interview_type, status, overall_score, feedback, transcript):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO interviews (user_id, interview_type, status, overall_score, feedback_json, transcript_json)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, interview_type, status, overall_score, json.dumps(feedback), json.dumps(transcript)))
    conn.commit()
    conn.close()

def get_interviews(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM interviews WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['feedback'] = json.loads(r['feedback_json']) if r['feedback_json'] else {}
        r['transcript'] = json.loads(r['transcript_json']) if r['transcript_json'] else []
        result.append(r)
    return result

def save_roadmap(user_id, company, duration, roadmap_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO roadmaps (user_id, company, duration, roadmap_json)
    VALUES (?, ?, ?, ?)
    """, (user_id, company, duration, json.dumps(roadmap_data)))
    conn.commit()
    conn.close()

def get_roadmaps(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM roadmaps WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['roadmap_data'] = json.loads(r['roadmap_json']) if r['roadmap_json'] else {}
        result.append(r)
    return result

def get_settings(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM settings WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def save_settings(user_id, dark_mode, api_key_gemini, api_key_github):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE settings
    SET dark_mode = ?, api_key_gemini = ?, api_key_github = ?
    WHERE user_id = ?
    """, (dark_mode, api_key_gemini, api_key_github, user_id))
    conn.commit()
    conn.close()

def log_analytics_event(user_id, event_type, event_details):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO analytics (user_id, event_type, event_details_json)
    VALUES (?, ?, ?)
    """, (user_id, event_type, json.dumps(event_details)))
    conn.commit()
    conn.close()

def get_analytics(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analytics WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['event_details'] = json.loads(r['event_details_json']) if r['event_details_json'] else {}
        result.append(r)
    return result

# Chat CRUD Helper operations
def create_chat_session(user_id, title):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO chat_sessions (user_id, title, is_pinned)
    VALUES (?, ?, 0)
    """, (user_id, title))
    conn.commit()
    session_id = cursor.lastrowid
    conn.close()
    return session_id

def delete_chat_session(session_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()

def toggle_chat_session_pin(session_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_pinned FROM chat_sessions WHERE id = ?", (session_id,))
    row = cursor.fetchone()
    if row:
        new_val = 1 if row[0] == 0 else 0
        cursor.execute("UPDATE chat_sessions SET is_pinned = ? WHERE id = ?", (new_val, session_id))
        conn.commit()
    conn.close()

def add_chat_message(session_id, role, content):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO chat_messages (session_id, role, content)
    VALUES (?, ?, ?)
    """, (session_id, role, content))
    conn.commit()
    conn.close()

def get_chat_sessions(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chat_sessions WHERE user_id = ? ORDER BY is_pinned DESC, created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_chat_messages(session_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC", (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def save_predictions(user_id, prediction_type, prediction_value_json):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO predictions (user_id, prediction_type, prediction_value_json)
    VALUES (?, ?, ?)
    """, (user_id, prediction_type, json.dumps(prediction_value_json)))
    conn.commit()
    conn.close()

def get_latest_predictions(user_id, prediction_type):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM predictions WHERE user_id = ? AND prediction_type = ? ORDER BY created_at DESC LIMIT 1", (user_id, prediction_type))
    row = cursor.fetchone()
    conn.close()
    if row:
        r = dict(row)
        r['prediction_value'] = json.loads(r['prediction_value_json']) if r['prediction_value_json'] else {}
        return r
    return None

# RAG Document Management operations
def save_uploaded_document(user_id, file_name, file_type, doc_type, size_kb, extracted_text):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO documents (user_id, file_name, file_type, doc_type, file_size_kb, extracted_text)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, file_name, file_type, doc_type, size_kb, extracted_text))
    conn.commit()
    doc_id = cursor.lastrowid
    conn.close()
    return doc_id

def delete_uploaded_document(user_id, doc_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
    conn.commit()
    conn.close()

def rename_uploaded_document(user_id, doc_id, new_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE documents SET file_name = ? WHERE id = ? AND user_id = ?", (new_name, doc_id, user_id))
    conn.commit()
    conn.close()

def get_uploaded_documents(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_document_by_id(user_id, doc_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ? AND user_id = ?", (doc_id, user_id))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

# RAG Search and Chat history logging
def log_rag_search(user_id, query, results_count):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO rag_search_history (user_id, query, results_count)
    VALUES (?, ?, ?)
    """, (user_id, query, results_count))
    conn.commit()
    conn.close()

def get_rag_search_history(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rag_search_history WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def save_rag_chat_message(user_id, session_id, role, content, citations_list):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO rag_chat_history (user_id, session_id, role, content, citations_json)
    VALUES (?, ?, ?, ?, ?)
    """, (user_id, session_id, role, content, json.dumps(citations_list)))
    conn.commit()
    conn.close()

def get_rag_chat_history(user_id, session_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rag_chat_history WHERE user_id = ? AND session_id = ? ORDER BY created_at ASC", (user_id, session_id))
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        r = dict(row)
        r['citations'] = json.loads(r['citations_json']) if r['citations_json'] else []
        result.append(r)
    return result

def get_rag_analytics_stats(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Total documents uploaded
    cursor.execute("SELECT COUNT(*) FROM documents WHERE user_id = ?", (user_id,))
    doc_count = cursor.fetchone()[0]
    
    # 2. Total file size
    cursor.execute("SELECT SUM(file_size_kb) FROM documents WHERE user_id = ?", (user_id,))
    total_size = cursor.fetchone()[0] or 0
    
    # 3. Document types counts
    cursor.execute("SELECT doc_type, COUNT(*) FROM documents WHERE user_id = ? GROUP BY doc_type", (user_id,))
    type_counts = dict(cursor.fetchall())
    
    # 4. Search queries count
    cursor.execute("SELECT COUNT(*) FROM rag_search_history WHERE user_id = ?", (user_id,))
    search_count = cursor.fetchone()[0]
    
    conn.close()
    return {
        "document_count": doc_count,
        "total_size_kb": total_size,
        "type_counts": type_counts,
        "search_count": search_count
    }

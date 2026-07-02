import bcrypt
import streamlit as st
import hashlib
import binascii

def hash_password(password: str) -> str:
    """Hashes a password using bcrypt with fallback to hashlib pbkdf2 if needed."""
    try:
        # Bcrypt expects bytes
        passwd_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(passwd_bytes, salt)
        return hashed.decode('utf-8')
    except Exception as e:
        # Fallback to hashlib in case of any platform errors
        salt = hashlib.sha256(password.encode('utf-8')).hexdigest()[:16]
        dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        hashed_hex = binascii.hexlify(dk).decode('utf-8')
        return f"pbkdf2:{salt}:{hashed_hex}"

def verify_password(password: str, hashed: str) -> bool:
    """Verifies password against stored hash."""
    if not password or not hashed:
        return False
        
    if hashed.startswith("pbkdf2:"):
        try:
            _, salt, hashed_hex = hashed.split(":")
            dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
            target = binascii.hexlify(dk).decode('utf-8')
            return target == hashed_hex
        except Exception:
            return False
            
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        # Fallback checking attempt in case hashes got mixed
        try:
            salt = hashlib.sha256(password.encode('utf-8')).hexdigest()[:16]
            dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
            target = binascii.hexlify(dk).decode('utf-8')
            # Check if pbkdf2 match matches the end part of string
            return target in hashed
        except Exception:
            return False

def check_auth():
    """Route protector and common sidebar renderer to be placed at the top of every page in pages/."""
    # Check if session is verified
    if "authenticated" not in st.session_state or not st.session_state.authenticated:
        st.warning("🔒 Access Denied. Please sign in to access this page.")
        st.switch_page("app.py")
        st.stop()
        
    # Render common Logout action at the bottom of the sidebar
    with st.sidebar:
        st.write("---")
        if st.button("🚪 Sign Out", key="sidebar_logout_btn_global", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_profile = None
            st.session_state.current_user_id = None
            st.success("Signed out successfully!")
            st.switch_page("app.py")
            st.stop()

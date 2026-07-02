import streamlit as st
from utils.helpers import inject_custom_css
from chatbot import show_chatbot_interface

st.set_page_config(page_title="Career Chatbot - Placement Copilot", page_icon="💬", layout="wide")
from utils.auth import check_auth
check_auth()
inject_custom_css()
show_chatbot_interface()

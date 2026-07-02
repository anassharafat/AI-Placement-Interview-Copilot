import logging
import streamlit as st
import os
import json

# Setup centralized logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("placement_copilot.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("PlacementCopilot")

def get_logger(name: str):
    return logging.getLogger(f"PlacementCopilot.{name}")

def inject_custom_css():
    """Reads style.css and injects it as Markdown HTML style code into the Streamlit session."""
    # Find relative assets path
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    css_path = os.path.join(base_dir, "assets", "css", "style.css")
    
    if os.path.exists(css_path):
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                css_data = f.read()
                st.markdown(f"<style>{css_data}</style>", unsafe_allow_html=True)
        except Exception as e:
            logger.error(f"Error injecting CSS: {e}")
    else:
        logger.warning(f"CSS file not found at {css_path}")

def safe_json_loads(json_str: str, default_val=None):
    """Parses JSON output from Gemini. Handles markdown fences codeblocks if outputted."""
    if not json_str:
        return default_val if default_val is not None else {}
    
    cleaned = json_str.strip()
    # Check for and remove markdown code fences
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
        
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
        
    cleaned = cleaned.strip()
    
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode failure: {e}. Payload length: {len(json_str)}")
        # Simple extraction attempt if it contains a block
        try:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                return json.loads(cleaned[start:end+1])
        except Exception:
            pass
        return default_val if default_val is not None else {}

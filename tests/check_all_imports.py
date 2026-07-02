import sys
import os

# Add parent directory to path so we can import local modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("Starting Import Audits...")

# 1. Check third-party packages
libs = [
    ("streamlit", "streamlit"),
    ("google.generativeai", "google-generativeai"),
    ("langchain", "langchain"),
    ("langchain_community", "langchain-community"),
    ("langchain_google_genai", "langchain-google-genai"),
    ("langgraph", "langgraph"),
    ("faiss", "faiss-cpu"),
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("plotly", "plotly"),
    ("sklearn", "scikit-learn"),
    ("pydantic", "pydantic"),
    ("dotenv", "python-dotenv"),
    ("fastapi", "fastapi"),
    ("uvicorn", "uvicorn"),
    ("pdfplumber", "pdfplumber"),
    ("docx", "python-docx"),
    ("openpyxl", "openpyxl"),
    ("reportlab", "reportlab"),
    ("requests", "requests")
]

failed_libs = []
for module_name, package_name in libs:
    try:
        __import__(module_name)
        print(f"[OK] Third-party: {module_name} imported successfully.")
    except ImportError as e:
        print(f"[FAIL] Third-party: {module_name} (package: {package_name}) failed to import: {e}")
        failed_libs.append(package_name)

# 2. Check local workspace modules
local_mods = [
    "config",
    "database.database",
    "database.models",
    "rag.embedding",
    "rag.vector_store",
    "utils.parser",
    "utils.helpers",
    "utils.export",
    "utils.charts",
    "agents.state",
    "agents.resume_agent",
    "agents.ats_agent",
    "agents.github_agent",
    "agents.linkedin_agent",
    "agents.leetcode_agent",
    "agents.interview_agent",
    "agents.career_agent",
    "agents.roadmap_agent",
    "agents.job_agent",
    "agents.salary_agent",
    "agents.analytics_agent",
    "agents.workflow",
    "mcp.server",
    "chatbot"
]

failed_mods = []
for mod in local_mods:
    try:
        __import__(mod)
        print(f"[OK] Local Module: {mod} imported successfully.")
    except Exception as e:
        print(f"[FAIL] Local Module: {mod} failed to import: {e}")
        failed_mods.append(mod)

if failed_libs or failed_mods:
    print("\n[ALERT] Import Audit Failed!")
    sys.exit(1)
else:
    print("\n[SUCCESS] All imports verified successfully!")
    sys.exit(0)

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directories configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# API Credentials
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# Port setups
PORT = int(os.getenv("PORT", 8501))
MCP_PORT = int(os.getenv("MCP_PORT", 8000))

# DB and Vector database filepaths
DATABASE_PATH = os.path.join(BASE_DIR, os.getenv("DATABASE_PATH", "placement_copilot.db"))
FAISS_INDEX_PATH = os.path.join(BASE_DIR, os.getenv("FAISS_INDEX_PATH", "faiss_index"))

# CSS/Aesthetics directories
CSS_DIR = os.path.join(BASE_DIR, "assets", "css")
IMAGES_DIR = os.path.join(BASE_DIR, "assets", "images")

# Ensure directories exist
os.makedirs(CSS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

# Google GenAI Models mapping
GEMINI_MODEL = "gemini-1.5-flash"
GEMINI_PRO_MODEL = "gemini-1.5-pro"
EMBEDDING_MODEL = "models/text-embedding-004"

# AI Placement & Interview Copilot

An advanced, production-grade AI platform designed to guide students from resume analysis and ATS optimization to career roadmapping, GitHub code review, LeetCode recommendations, and interactive mock interviews.

Powered by **Google Gemini**, coordinated with **LangGraph**, backed by **SQLite** and **FAISS**, and deployed on **Streamlit**.

---

## 🏗️ System Architecture

```mermaid
graph TD
    User[Student Interface] --> StreamlitApp[Streamlit: app.py]
    StreamlitApp --> Pages[Pages Module: pages/*]
    StreamlitApp --> DB[SQLite Database Engine]
    StreamlitApp --> VectorDB[FAISS Local Index]
    
    Pages --> MultiAgent[LangGraph Orchestrator]
    MultiAgent --> ResumeAgent[Resume Analyzer Node]
    MultiAgent --> AtsAgent[ATS Compatibility Node]
    MultiAgent --> GithubAgent[GitHub Code Review Node]
    MultiAgent --> LeetcodeAgent[DSA Trainer Node]
    MultiAgent --> InterviewAgent[Mock Q&A Interview Node]
    MultiAgent --> JobAgent[Job Matcher Node]
    MultiAgent --> SalaryAgent[Linear Regression Predictor]
    
    MultiAgent --> GeminiAPI[Google Gemini APIs]
    
    StreamlitApp --> MCPAgent[MCP server thread: port 8000]
```

---

## 📂 Project Structure

```
├── assets/
│   └── css/
│       └── style.css            # Custom CSS styles (Glassmorphism, gradients)
├── database/
│   ├── database.py             # SQLite connection pools, migrations, CRUD
│   └── models.py               # Pydantic schema validation structures
├── rag/
│   ├── embedding.py            # Gemini text-embedding connector wrapper
│   └── vector_store.py         # FAISS indexing, loading, semantic search
├── agents/
│   ├── state.py                # TypedDict state structure
│   ├── resume_agent.py         # Evaluates resume sections, verbs, action logs
│   ├── ats_agent.py            # Matches job description and resume keywords
│   ├── github_agent.py         # Audits repositories codes and commits
│   ├── linkedin_agent.py       # Scores headlines and summarizations SEO
│   ├── leetcode_agent.py       # Plans DSA topics and daily challenges
│   ├── interview_agent.py      # Runs live conversational Q&A grading loop
│   ├── career_agent.py         # Directs chatbot counselor queries
│   ├── roadmap_agent.py        # Maps timeline milestone roadmaps (days 30-180)
│   ├── job_agent.py            # Queries matching roles and required skills
│   ├── salary_agent.py         # Trains regression algorithms to value candidates
│   ├── analytics_agent.py      # Compiles scoring trend metrics dataframes
│   └── workflow.py             # LangGraph state machine sequencer
├── utils/
│   ├── parser.py               # Document text parsers (PDF, Word, Text)
│   ├── helpers.py              # Log configs, markdown decoders, CSS injection
│   ├── export.py               # Document builders (PDF, Excel, MD, JSON)
│   └── charts.py               # Plotly dashboard gauges, radars, timelines
├── mcp/
│   └── server.py               # Model Context Protocol FastAPI JSON-RPC server
├── pages/
│   ├── 1_Dashboard.py          # Dashboard with multi-agent pipeline trigger
│   ├── 2_Resume_Analyzer.py    # Uplinks resume documents, parses paragraphs
│   ├── 3_ATS_Checker.py        # Job match percentage metrics
│   ├── 4_GitHub_Analyzer.py    # Public repos audit dashboard
│   ├── 5_LinkedIn_Analyzer.py  # Headline & summary SEO checks
│   ├── 6_Mock_Interview.py     # Live mock room (technical/HR) with audio
│   ├── 7_LeetCode_Coach.py     # DSA practice tracker
│   ├── 8_Career_Roadmap.py     # Milestone timelines gantt
│   ├── 9_Job_Recommendation.py # Matched jobs & scikit-learn salaries
│   ├── 10_Analytics.py         # Plotly lines trend visualizers
│   ├── 11_Settings.py          # Database stats & maintenance purge forms
│   └── 12_Career_Chatbot.py    # Counsel chatbot log
├── app.py                      # Main launcher, initializes sqlite and background thread
├── requirements.txt            # Package listings
├── Dockerfile                  # Linux container configurations
├── .dockerignore               # Cache files database overrides
└── README.md                   # System documentation
```

---

## ⚡ Setup & Installation

### Local Manual Launch

1. Clone the project files to your desktop workspace:
   ```bash
   cd "c:\Users\Anas\Desktop\5 DAY AI AGENT PROJECTS"
   ```

2. Create and source a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows powershell:
   .\venv\Scripts\Activate.ps1
   ```

3. Install required package wheels:
   ```bash
   pip install -r requirements.txt
   ```

4. Create your `.env` configuration from template:
   ```bash
   cp .env.example .env
   # Add your Google Gemini API Key and GitHub token in .env
   ```

5. Launch the Streamlit dashboard app:
   ```bash
   streamlit run app.py
   ```
   The application will automatically initialize the database schema and launch the MCP JSON-RPC service concurrently on port 8000!

---

### Docker Containerized Launch

If you want to run the system inside a virtualized environment:

1. Build the docker image locally:
   ```bash
   docker build -t placement-copilot:latest .
   ```

2. Launch container with exposed ports:
   ```bash
   docker run -p 8501:8501 -p 8000:8000 --env-file .env placement-copilot:latest
   ```
   Browse your local panels at `http://localhost:8501`!

---

## 🛠️ Model Context Protocol (MCP) Interface

The platform starts a Model Context Protocol server concurrently on port `8000`. Other AI models can hook up to compile placement readiness details.

- **`GET /tools`**: Lists available hooks:
  - `query_candidate_profile`: SQLite queries.
  - `search_resume_vectors`: Semantic FAISS search queries.
  - `get_latest_roadmap`: Current company prep roadmap query.
- **`POST /tools/call`**: Executes selected tool.
- **`GET /resources`**: Retrieves static details like database schemas.

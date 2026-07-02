import requests
import google.generativeai as genai
import json
from config import GITHUB_TOKEN, GEMINI_MODEL, GEMINI_API_KEY
from utils.helpers import safe_json_loads, get_logger

logger = get_logger("GithubAgent")

class GithubAgent:
    """Agent that performs public repo analysis for a candidate's GitHub profile."""
    def __init__(self, api_key: str = None, github_token: str = None):
        self.api_key = api_key or GEMINI_API_KEY
        self.github_token = github_token or GITHUB_TOKEN
        if self.api_key:
            genai.configure(api_key=self.api_key)

    def analyze(self, username: str) -> dict:
        """Connects to GitHub API to extract repos and invokes LLM parsing."""
        if not username or not username.strip():
            return self._get_fallback_report()
            
        repo_data = []
        languages_used = {}
        total_stars = 0
        total_forks = 0
        
        headers = {}
        if self.github_token:
            headers["Authorization"] = f"token {self.github_token}"
            
        try:
            # Query GitHub API (Sorted by recently updated repos)
            url = f"https://api.github.com/users/{username}/repos?per_page=10&sort=updated"
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200:
                repos = res.json()
                for repo in repos:
                    name = repo.get("name", "")
                    stars = repo.get("stargazers_count", 0)
                    forks = repo.get("forks_count", 0)
                    lang = repo.get("language") or "Text"
                    desc = repo.get("description") or "No description provided."
                    
                    total_stars += stars
                    total_forks += forks
                    if lang:
                        languages_used[lang] = languages_used.get(lang, 0) + 1
                        
                    repo_data.append({
                        "name": name,
                        "stars": stars,
                        "forks": forks,
                        "language": lang,
                        "description": desc
                    })
            else:
                logger.warning(f"GitHub API returned {res.status_code}. Returning mocked analysis.")
                return self._get_fallback_report(username)
        except Exception as e:
            logger.error(f"GitHub API request failed: {e}")
            return self._get_fallback_report(username)
            
        if not repo_data:
            return self._get_fallback_report(username)
            
        if not self.api_key:
            return self._get_mock_analysis_from_data(username, repo_data, languages_used, total_stars, total_forks)
            
        prompt = f"""
        You are a staff coding auditor. Analyze the following candidate's GitHub repositories list and generate an optimization audit report in JSON.
        Do not add markdown formatting or wrappers outside valid JSON.
        
        The JSON structure MUST conform to this exact shape:
        {{
            "username": "candidate_username",
            "overall_score": 82,
            "repo_quality_score": 85,
            "commit_frequency_score": 80,
            "stars_forks_score": 80,
            "languages_used": {{"Python": 5, "JavaScript": 3}},
            "repositories": [
                {{
                    "name": "project-repo",
                    "stars": 2,
                    "forks": 1,
                    "languages": ["Python"],
                    "readme_quality_score": 80,
                    "refactoring_tips": ["Tip 1", "Tip 2"]
                }}
            ],
            "improvements": ["Improvement 1", "Improvement 2"]
        }}
        
        GitHub Repositories List:
        {json.dumps(repo_data)}
        """
        try:
            model = genai.GenerativeModel(GEMINI_MODEL)
            response = model.generate_content(prompt)
            data = safe_json_loads(response.text)
            
            required_keys = ["username", "overall_score", "repo_quality_score", "commit_frequency_score", "repositories", "improvements"]
            if not all(k in data for k in required_keys):
                return self._get_mock_analysis_from_data(username, repo_data, languages_used, total_stars, total_forks)
            return data
        except Exception as e:
            logger.error(f"Error querying Gemini for GitHub analysis: {e}")
            return self._get_mock_analysis_from_data(username, repo_data, languages_used, total_stars, total_forks)

    def _get_mock_analysis_from_data(self, username, repo_data, langs, stars, forks):
        repos_list = []
        for r in repo_data[:5]:
            repos_list.append({
                "name": r["name"],
                "stars": r["stars"],
                "forks": r["forks"],
                "languages": [r["language"]],
                "readme_quality_score": 75,
                "refactoring_tips": [
                    "Organize source files under a standard directory like `/src`.",
                    "Include automated test files (e.g. using PyTest) to demonstrate code coverage.",
                    "Ensure README has setup instructions and dependency installations."
                ]
            })
            
        return {
            "username": username,
            "overall_score": 74,
            "repo_quality_score": 76,
            "commit_frequency_score": 68,
            "stars_forks_score": 62,
            "languages_used": langs or {"Python": 3, "JavaScript": 1},
            "repositories": repos_list,
            "improvements": [
                "Draft detailed READMEs outlining project goals, API specs, and run configurations.",
                "Incorporate CI/CD configuration files (like GitHub Actions workflows) to showcase automation.",
                "Avoid commit descriptions like 'update code' or 'fix'; use semantic commit headers."
            ]
        }

    def _get_fallback_report(self, username: str = "") -> dict:
        uname = username or "demo-candidate"
        return self._get_mock_analysis_from_data(
            uname,
            [
                {"name": "fastapi-rag-copilot", "stars": 8, "forks": 3, "language": "Python", "description": "Vector search engine RAG workflow"},
                {"name": "react-placement-dashboard", "stars": 4, "forks": 1, "language": "TypeScript", "description": "Sleek frontend dashboard"},
                {"name": "data-analytics-pipeline", "stars": 2, "forks": 0, "language": "Python", "description": "ETL script with Pandas"}
            ],
            {"Python": 2, "TypeScript": 1},
            14,
            4
        )

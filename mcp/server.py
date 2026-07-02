from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import uvicorn
from database.database import get_default_user, get_latest_resume, get_roadmaps
from rag.vector_store import VectorDB
from agents.roadmap_agent import RoadmapAgent

app = FastAPI(
    title="Placement Copilot MCP Server",
    description="Model Context Protocol HTTP Server for external AI agents to query student readiness data.",
    version="1.0.0"
)

# Standard schemas
class ToolCallRequest(BaseModel):
    name: str
    arguments: Dict[str, Any]

class ToolDefinition(BaseModel):
    name: str
    description: str
    inputSchema: Dict[str, Any]

@app.get("/tools", response_model=List[ToolDefinition])
def list_tools():
    """List available MCP tools for client models."""
    return [
        ToolDefinition(
            name="query_candidate_profile",
            description="Fetches target role, target company, and basic student info.",
            inputSchema={"type": "object", "properties": {}}
        ),
        ToolDefinition(
            name="search_resume_vectors",
            description="Searches candidate resume sections semantically via FAISS vector database.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Semantic query matching resume skills/projects"},
                    "limit": {"type": "integer", "default": 3}
                },
                "required": ["query"]
            }
        ),
        ToolDefinition(
            name="get_latest_roadmap",
            description="Retrieves the detailed preparation milestones timeline for the target company.",
            inputSchema={"type": "object", "properties": {}}
        )
    ]

@app.post("/tools/call")
def call_tool(request: ToolCallRequest):
    """Executes target tool based on client request."""
    tool_name = request.name
    args = request.arguments
    
    if tool_name == "query_candidate_profile":
        profile = get_default_user()
        if not profile:
            return {"content": [{"type": "text", "text": "No candidate profile found."}]}
            
        resume = get_latest_resume(profile["id"])
        resume_score = resume.get("parsed_json", {}).get("overall_quality_score", "N/A") if resume else "N/A"
        
        details = (
            f"Candidate Name: {profile['name']}\n"
            f"Email: {profile['email']}\n"
            f"Target Role: {profile['target_role']}\n"
            f"Target Company: {profile['target_company']}\n"
            f"Latest Resume Score: {resume_score}"
        )
        return {"content": [{"type": "text", "text": details}]}
        
    elif tool_name == "search_resume_vectors":
        query = args.get("query")
        limit = args.get("limit", 3)
        if not query:
            raise HTTPException(status_code=400, detail="Missing required argument 'query'")
            
        vdb = VectorDB()
        results = vdb.similarity_search(query, k=limit)
        
        matches = []
        for i, doc in enumerate(results):
            matches.append(f"Result {i+1}:\n{doc.page_content}\nMetadata: {doc.metadata}")
            
        text_resp = "\n\n".join(matches) if matches else "No semantic matches found."
        return {"content": [{"type": "text", "text": text_resp}]}
        
    elif tool_name == "get_latest_roadmap":
        profile = get_default_user()
        if not profile:
            return {"content": [{"type": "text", "text": "No candidate profile found."}]}
            
        roadmaps = get_roadmaps(profile["id"])
        if not roadmaps:
            # Generate a default fallback roadmap
            agent = RoadmapAgent()
            rm = agent.generate_roadmap(profile["target_company"], profile["target_role"], 90)
            return {"content": [{"type": "text", "text": f"Generated default roadmap:\n{rm}"}]}
            
        latest = roadmaps[0]
        return {"content": [{"type": "text", "text": f"Latest Roadmap details:\n{latest['roadmap_data']}"}]}
        
    else:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found.")

@app.get("/resources")
def list_resources():
    """Exposes static database references."""
    return [
        {
            "uri": "placement://database/schema",
            "name": "SQLite Schema details",
            "description": "Details of the primary relational placement tables."
        }
    ]

@app.get("/resources/read")
def read_resource(uri: str):
    """Exposes target resource data stream."""
    if uri == "placement://database/schema":
        schema_details = (
            "Tables:\n"
            "- users: Profile configuration.\n"
            "- resumes: Extracted text and quality indices.\n"
            "- ats_scans: Scored keywords matching job criteria.\n"
            "- github_analyses: Repos audit histories.\n"
            "- linkedin_analyses: Branding checklist audits.\n"
            "- leetcode_profiles: Coding topic analytics.\n"
            "- interviews: QA conversation transcripts.\n"
            "- roadmaps: Career path calendars.\n"
            "- settings: Application state credentials."
        )
        return {"content": [{"type": "text", "text": schema_details}]}
    else:
        raise HTTPException(status_code=404, detail=f"Resource '{uri}' not found.")

def start_mcp_server(host="0.0.0.0", port=8000):
    config = uvicorn.Config(app, host=host, port=port)
    server = uvicorn.Server(config)
    server.run()

if __name__ == "__main__":
    start_mcp_server()

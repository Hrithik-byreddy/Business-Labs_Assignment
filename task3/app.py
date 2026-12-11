import os
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Meeting to Scope API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
KB_URL = os.getenv("KNOWLEDGE_BRAIN_URL", "http://127.0.0.1:8001")


class MeetingRequest(BaseModel):
    transcript: str = Field(min_length=20)
    prior_scope: Optional[list[str]] = None


class ApprovalRequest(BaseModel):
    approved: bool


projects: dict[str, dict] = {}


def feasibility(question: str) -> dict:
    return {"question": question, "result": "Existing product settings may solve this; verify with Knowledge Brain."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/meetings/analyze")
async def analyze(payload: MeetingRequest):
    transcript = payload.transcript
    lower = transcript.lower()
    requirements = []
    for phrase in ["search", "payment", "refund", "email", "dashboard", "member", "custom code"]:
        if phrase in lower:
            requirements.append(phrase.title())

    prior = payload.prior_scope or []
    new_items = [item for item in requirements if item not in prior]
    removed_items = [item for item in prior if item not in requirements]

    async with httpx.AsyncClient(timeout=20) as client:
        try:
            response = await client.post(
                f"{KB_URL}/api/knowledge/answer",
                json={"question": "Can existing product settings solve these requirements?", "max_results": 3},
            )
            evidence = response.json() if response.status_code == 200 else {"sources": []}
        except httpx.HTTPError:
            evidence = {"sources": []}

    scope = [
        {"requirement": item, "deliverable": f"Configure or implement {item.lower()}", "hours": 4 if item != "Custom Code" else 16}
        for item in requirements
    ]
    total_hours = sum(item["hours"] for item in scope)
    project_id = str(abs(hash(transcript + str(datetime.now(timezone.utc)))))
    result = {
        "id": project_id,
        "requirements": requirements,
        "scope": scope,
        "estimated_hours": total_hours,
        "proposal": f"We propose delivery of {len(scope)} scoped work items in approximately {total_hours} hours.",
        "new_items": new_items,
        "removed_items": removed_items,
        "knowledge_sources": evidence.get("sources", []),
        "approved": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    projects[project_id] = result
    return result


@app.post("/api/meetings/{project_id}/approve")
def approve(project_id: str, payload: ApprovalRequest):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    projects[project_id]["approved"] = payload.approved
    projects[project_id]["approved_at"] = datetime.now(timezone.utc).isoformat()
    return projects[project_id]

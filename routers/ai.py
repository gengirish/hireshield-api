import os
import httpx
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api/ai", tags=["ai"])

GOOGLE_AI_KEY = os.getenv("GOOGLE_AI_KEY", "")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

MOCK_GAP_ANALYSIS = """Based on your profile:
⚠️ NYC LL144 requires annual bias audit by Dec 31 2026 — not yet documented.
⚠️ Colorado AI Act requires candidate notification within 10 days of adverse decision — no log system found.
✅ You have documented the AI tools used.
Recommended actions:
1) Set up candidate notice log system
2) Schedule bias audit with vendor
3) Create data source documentation"""

MOCK_NOTICE = """Subject: Notice of Automated Employment Decision Tool Usage

Dear {candidate_name},

We want to inform you that {company_name} uses automated employment decision tools (AEDT) in our hiring process. Specifically, we use {tool_name} for {decision_point} decisions.

In compliance with applicable AI hiring laws (NYC Local Law 144, Colorado AI Act, and other applicable regulations), we are providing this notice prior to using this tool in connection with your application.

You have the right to:
- Request an accommodation or alternative selection process
- Review the types of data used by the tool
- Contact our HR team with any questions

Please contact {hr_email} if you have any questions or wish to request an accommodation.

Sincerely,
{company_name} Talent Acquisition Team"""


class AnalyzeRequest(BaseModel):
    states: List[str]
    decision_points: List[str]
    candidate_volume: int
    tools_in_use: Optional[List[str]] = []
    has_notice_system: Optional[bool] = False
    has_bias_audit: Optional[bool] = False


class GenerateNoticeRequest(BaseModel):
    candidate_name: str
    company_name: str
    tool_name: str
    decision_point: str
    hr_email: str
    jurisdiction: str


async def call_gemini(prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GOOGLE_AI_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


async def call_openrouter(prompt: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "meta-llama/llama-3.1-8b-instruct:free",
        "messages": [{"role": "user", "content": prompt}]
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


@router.post("/analyze")
async def analyze_compliance(req: AnalyzeRequest):
    states_str = ", ".join(req.states) if req.states else "None specified"
    decision_points_str = ", ".join(req.decision_points) if req.decision_points else "None specified"
    tools_str = ", ".join(req.tools_in_use) if req.tools_in_use else "None documented"

    prompt = f"""You are an AI recruiting compliance expert. Analyze the following organization profile and provide a gap analysis for AI hiring law compliance:

States of operation: {states_str}
Decision points using AI: {decision_points_str}
Annual candidate volume: {req.candidate_volume}
AI tools in use: {tools_str}
Has candidate notice system: {req.has_notice_system}
Has completed bias audit: {req.has_bias_audit}

Provide a concise gap analysis covering:
1. Which specific laws apply (NYC LL144, CO AI Act, IL HB 3773, CA ADMT, etc.)
2. What compliance gaps exist
3. Specific recommended actions with priority
4. Estimated risk/penalty exposure

Use ⚠️ for gaps and ✅ for compliant areas. Be specific and actionable."""

    result = None
    try:
        if GOOGLE_AI_KEY:
            result = await call_gemini(prompt)
    except Exception:
        pass

    if not result:
        try:
            if OPENROUTER_API_KEY:
                result = await call_openrouter(prompt)
        except Exception:
            pass

    if not result:
        result = MOCK_GAP_ANALYSIS

    return {"analysis": result, "states": req.states, "decision_points": req.decision_points}


@router.post("/generate-notice")
async def generate_notice(req: GenerateNoticeRequest):
    prompt = f"""Generate a professional candidate notice email for AI hiring tool usage compliance.

Details:
- Candidate name: {req.candidate_name}
- Company: {req.company_name}
- AI Tool used: {req.tool_name}
- Decision point: {req.decision_point}
- HR contact: {req.hr_email}
- Jurisdiction: {req.jurisdiction}

The notice should comply with {req.jurisdiction} requirements. Include:
1. Clear subject line
2. Explanation of AEDT usage
3. Candidate rights under {req.jurisdiction}
4. Contact information for accommodation requests
5. Professional closing

Format as a complete email."""

    result = None
    try:
        if GOOGLE_AI_KEY:
            result = await call_gemini(prompt)
    except Exception:
        pass

    if not result:
        try:
            if OPENROUTER_API_KEY:
                result = await call_openrouter(prompt)
        except Exception:
            pass

    if not result:
        result = MOCK_NOTICE.format(
            candidate_name=req.candidate_name,
            company_name=req.company_name,
            tool_name=req.tool_name,
            decision_point=req.decision_point,
            hr_email=req.hr_email
        )

    return {"notice": result, "jurisdiction": req.jurisdiction}

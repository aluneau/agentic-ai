import logging
from fastapi import FastAPI
from pydantic import BaseModel

from app.agents import create_team_lead_workflow

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI()

# Team lead multi-agent workflow
team_lead = create_team_lead_workflow()


class Query(BaseModel):
    question: str


@app.post("/analyze")
def analyze_case(q: Query):
    """
    Team lead multi-agent workflow for case analysis

    This endpoint:
    1. Fetches case and Jira data
    2. Filters PII/sensitive data
    3. Routes to appropriate technical experts
    4. Synthesizes expert recommendations
    5. Returns final analysis
    """
    logger.info(f"[TeamLead] Received case query: {q.question}")

    result = team_lead.invoke({
        "messages": [{"role": "user", "content": q.question}]
    })

    # Return the final synthesized recommendation
    final_message = result["messages"][-1].content
    logger.info(f"[TeamLead] Final recommendation ready")

    return {
        "response": final_message,
        "case_id": result.get("case_id"),
        "experts_consulted": list(result.get("expert_consultations", {}).keys())
    }

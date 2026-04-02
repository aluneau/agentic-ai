"""
Team Lead Multi-Agent System with LangGraph
Architecture skeleton with placeholder implementations
"""
from typing import Literal
from typing_extensions import TypedDict
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import create_react_agent
import logging

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL

logger = logging.getLogger(__name__)


# ============================================================================
# STATE DEFINITION
# ============================================================================

class TeamLeadState(MessagesState):
    """State that flows through the entire workflow"""
    case_id: str | None = None
    jira_state: dict | None = None
    filtered_data: dict | None = None
    expert_consultations: dict = {}  # {expert_name: response}
    experts_needed: list[str] = []
    is_valid_query: bool = True
    validation_message: str | None = None


# ============================================================================
# PLACEHOLDER TOOLS (replace these gradually with real implementations)
# ============================================================================

@tool
def fetch_case_data(case_id: str) -> dict:
    """Fetch case data from support system (PLACEHOLDER)"""
    logger.info(f"[Tool] Fetching case data for: {case_id}")
    return {
        "case_id": case_id,
        "title": "Network connectivity issue in production",
        "description": "Customer reports intermittent timeouts",
        "customer_name": "ACME Corp",  # Will be filtered
        "customer_email": "admin@acme.com"  # Will be filtered
    }


@tool
def fetch_jira_state(case_id: str) -> dict:
    """Fetch related Jira tickets (PLACEHOLDER)"""
    logger.info(f"[Tool] Fetching Jira state for: {case_id}")
    return {
        "ticket": "NET-1234",
        "status": "In Progress",
        "assignee": "Network Team",
        "labels": ["networking", "production", "high-priority"]
    }


@tool
def get_networking_knowledge(query: str) -> str:
    """RAG/MCP for networking knowledge (PLACEHOLDER)"""
    logger.info(f"[Tool] Searching networking knowledge: {query}")
    return "Networking KB: Common cause of timeouts is MTU mismatch or firewall rules."


@tool
def get_storage_knowledge(query: str) -> str:
    """RAG/MCP for storage knowledge (PLACEHOLDER)"""
    logger.info(f"[Tool] Searching storage knowledge: {query}")
    return "Storage KB: Check disk I/O and NFS mount points for performance issues."


@tool
def get_security_knowledge(query: str) -> str:
    """RAG/MCP for security knowledge (PLACEHOLDER)"""
    logger.info(f"[Tool] Searching security knowledge: {query}")
    return "Security KB: Verify firewall rules and security group configurations."


@tool
def get_automation_knowledge(query: str) -> str:
    """RAG/MCP for automation knowledge (PLACEHOLDER)"""
    logger.info(f"[Tool] Searching automation knowledge: {query}")
    return "Automation KB: Consider creating automated health checks for this issue."


# ============================================================================
# EXPERT AGENTS (each with specialized tools)
# ============================================================================

def create_networking_expert():
    """Networking expert agent with RAG access"""
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[get_networking_knowledge],
        prompt="You are a networking expert. Analyze networking issues and provide technical recommendations."
    )


def create_storage_expert():
    """Storage expert agent with RAG access"""
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[get_storage_knowledge],
        prompt="You are a storage expert. Analyze storage and I/O issues and provide technical recommendations."
    )


def create_security_expert():
    """Security expert agent with RAG access"""
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[get_security_knowledge],
        prompt="You are a security expert. Analyze security configurations and provide recommendations."
    )


def create_automation_expert():
    """Automation expert agent with RAG access"""
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[get_automation_knowledge],
        prompt="You are an automation expert. Suggest automation solutions and best practices."
    )


# ============================================================================
# WORKFLOW NODES
# ============================================================================

def validate_query_node(state: TeamLeadState) -> TeamLeadState:
    """Step 0: Validate if the query is relevant to case management"""
    logger.info("[TeamLead] Step 0: Validating query relevance...")

    user_message = state["messages"][-1].content
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)

    prompt = f"""
You are a validator for a case management support system.

User query: "{user_message}"

Determine if this query is relevant to case management, support tickets, technical issues, or Jira tickets.

Irrelevant queries include:
- Weather questions
- General knowledge questions
- Unrelated topics

Respond with ONLY:
- "VALID" if the query is relevant to case management/support
- "INVALID: [reason]" if not relevant

Examples:
- "What is the weather in Paris?" -> INVALID: Query is about weather, not case management
- "Check status of CASE-12345" -> VALID
- "What is 2+2?" -> INVALID: Query is a general knowledge question, not related to support cases
"""

    response = llm.invoke(prompt)
    validation_result = response.content.strip()

    if validation_result.startswith("VALID"):
        logger.info("[TeamLead] Query validated as relevant")
        return {"is_valid_query": True}
    else:
        # Extract the reason from "INVALID: reason"
        reason = validation_result.replace("INVALID:", "").strip()
        logger.info(f"[TeamLead] Query rejected: {reason}")

        from langchain_core.messages import AIMessage
        return {
            "is_valid_query": False,
            "validation_message": f"I'm a case management assistant. {reason}",
            "messages": [AIMessage(content=f"I'm a case management assistant. {reason}")]
        }


def check_data_node(state: TeamLeadState) -> TeamLeadState:
    """Step 1: Check case and Jira state"""
    logger.info("[TeamLead] Step 1: Checking case and Jira data...")

    # Extract case_id from user message (simplified)
    user_message = state["messages"][-1].content
    case_id = "CASE-12345"  # TODO: Extract from message properly

    # Fetch data using tools
    case_data = fetch_case_data.invoke({"case_id": case_id})
    jira_data = fetch_jira_state.invoke({"case_id": case_id})

    return {
        "case_id": case_id,
        "jira_state": jira_data
    }


def filter_pii_node(state: TeamLeadState) -> TeamLeadState:
    """Step 2: Filter customer data (PII/sensitive info)"""
    logger.info("[TeamLead] Step 2: Filtering customer data...")

    # Simplified filtering - in real version, use proper PII detection
    case_data = fetch_case_data.invoke({"case_id": state["case_id"]})

    filtered = {
        "case_id": case_data["case_id"],
        "title": case_data["title"],
        "description": case_data["description"],
        # customer_name and customer_email removed
    }

    logger.info(f"[TeamLead] Filtered data: {filtered}")

    return {"filtered_data": filtered}


def route_experts_node(state: TeamLeadState) -> TeamLeadState:
    """Step 3: Team lead decides which experts to consult"""
    logger.info("[TeamLead] Step 3: Deciding which experts to consult...")

    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)

    prompt = f"""
You are a team lead analyzing a support case.

Case: {state["filtered_data"]}
Jira: {state["jira_state"]}

Which experts should we consult? Choose from:
- networking
- storage
- security
- automation

Respond with ONLY a comma-separated list of expert names.
Example: networking,security
"""

    response = llm.invoke(prompt)
    experts_str = response.content.strip().lower()
    experts_needed = [e.strip() for e in experts_str.split(",") if e.strip()]

    logger.info(f"[TeamLead] Will consult experts: {experts_needed}")

    return {"experts_needed": experts_needed}


def networking_expert_node(state: TeamLeadState) -> TeamLeadState:
    """Consult networking expert"""
    logger.info("[NetworkingExpert] Analyzing issue...")

    agent = create_networking_expert()
    query = f"Analyze this networking issue: {state['filtered_data']['description']}"

    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    response = result["messages"][-1].content

    # Store in state
    consultations = state.get("expert_consultations", {})
    consultations["networking"] = response

    return {"expert_consultations": consultations}


def storage_expert_node(state: TeamLeadState) -> TeamLeadState:
    """Consult storage expert"""
    logger.info("[StorageExpert] Analyzing issue...")

    agent = create_storage_expert()
    query = f"Analyze this storage issue: {state['filtered_data']['description']}"

    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    response = result["messages"][-1].content

    consultations = state.get("expert_consultations", {})
    consultations["storage"] = response

    return {"expert_consultations": consultations}


def security_expert_node(state: TeamLeadState) -> TeamLeadState:
    """Consult security expert"""
    logger.info("[SecurityExpert] Analyzing issue...")

    agent = create_security_expert()
    query = f"Analyze this security issue: {state['filtered_data']['description']}"

    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    response = result["messages"][-1].content

    consultations = state.get("expert_consultations", {})
    consultations["security"] = response

    return {"expert_consultations": consultations}


def automation_expert_node(state: TeamLeadState) -> TeamLeadState:
    """Consult automation expert"""
    logger.info("[AutomationExpert] Analyzing issue...")

    agent = create_automation_expert()
    query = f"Suggest automation for: {state['filtered_data']['description']}"

    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    response = result["messages"][-1].content

    consultations = state.get("expert_consultations", {})
    consultations["automation"] = response

    return {"expert_consultations": consultations}


def synthesize_node(state: TeamLeadState) -> TeamLeadState:
    """Step 4: Team lead synthesizes expert recommendations"""
    logger.info("[TeamLead] Step 4: Synthesizing expert recommendations...")

    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)

    consultations_text = "\n\n".join([
        f"{expert.upper()} EXPERT:\n{response}"
        for expert, response in state["expert_consultations"].items()
    ])

    prompt = f"""
You are a team lead synthesizing expert recommendations.

CASE: {state["filtered_data"]}

EXPERT CONSULTATIONS:
{consultations_text}

Draft a final recommendation that:
1. Summarizes the issue
2. Combines expert insights
3. Provides clear next steps
"""

    response = llm.invoke(prompt)
    final_recommendation = response.content

    logger.info("[TeamLead] Final recommendation drafted")

    # Add to messages for user
    from langchain_core.messages import AIMessage
    return {
        "messages": [AIMessage(content=final_recommendation)]
    }


# ============================================================================
# ROUTING LOGIC
# ============================================================================

def route_after_validation(state: TeamLeadState) -> Literal["check_data", "end"]:
    """Route based on query validation"""
    if state.get("is_valid_query", True):
        return "check_data"
    else:
        return "end"


def route_to_experts(state: TeamLeadState) -> list[str]:
    """Route to appropriate expert nodes based on team lead decision"""
    experts = state.get("experts_needed", [])

    # Map expert names to node names
    routes = []
    if "networking" in experts:
        routes.append("networking_expert")
    if "storage" in experts:
        routes.append("storage_expert")
    if "security" in experts:
        routes.append("security_expert")
    if "automation" in experts:
        routes.append("automation_expert")

    logger.info(f"[Routing] Will execute nodes: {routes}")

    # If no experts needed, go straight to synthesis
    return routes if routes else ["synthesize"]


def should_synthesize(state: TeamLeadState) -> Literal["synthesize"]:
    """All expert paths lead to synthesis"""
    return "synthesize"


# ============================================================================
# BUILD THE WORKFLOW
# ============================================================================

def create_team_lead_workflow():
    """Build the complete team lead workflow"""
    logger.info("[TeamLead] Building workflow graph...")

    workflow = StateGraph(TeamLeadState)

    # Add all nodes
    workflow.add_node("validate_query", validate_query_node)
    workflow.add_node("check_data", check_data_node)
    workflow.add_node("filter_pii", filter_pii_node)
    workflow.add_node("route_experts", route_experts_node)
    workflow.add_node("networking_expert", networking_expert_node)
    workflow.add_node("storage_expert", storage_expert_node)
    workflow.add_node("security_expert", security_expert_node)
    workflow.add_node("automation_expert", automation_expert_node)
    workflow.add_node("synthesize", synthesize_node)

    # Define the flow
    workflow.add_edge(START, "validate_query")

    # Conditional routing after validation
    workflow.add_conditional_edges(
        "validate_query",
        route_after_validation,
        {"check_data": "check_data", "end": END}
    )

    workflow.add_edge("check_data", "filter_pii")
    workflow.add_edge("filter_pii", "route_experts")

    # Conditional routing to experts (can execute multiple in parallel)
    workflow.add_conditional_edges(
        "route_experts",
        route_to_experts,
        ["networking_expert", "storage_expert", "security_expert", "automation_expert", "synthesize"]
    )

    # All experts flow to synthesis
    workflow.add_edge("networking_expert", "synthesize")
    workflow.add_edge("storage_expert", "synthesize")
    workflow.add_edge("security_expert", "synthesize")
    workflow.add_edge("automation_expert", "synthesize")

    workflow.add_edge("synthesize", END)

    logger.info("[TeamLead] Workflow compiled successfully")
    return workflow.compile()

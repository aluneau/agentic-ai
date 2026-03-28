from typing import Annotated, Literal
from typing_extensions import TypedDict
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import create_react_agent
import functools
import logging

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.agents.weather_expert import create_weather_agent
from app.agents.support_expert import create_support_agent

logger = logging.getLogger(__name__)


class SupervisorState(MessagesState):
    """State for supervisor workflow"""
    next: str


def create_supervisor_llm():
    """Create supervisor LLM for routing decisions"""
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    system_prompt = """You are a supervisor managing a team of expert agents:
- weather_expert: Handles weather-related queries
- support_expert: Handles support case searches and customer support questions

Analyze the user's question and decide which expert should handle it.
Respond with ONLY the expert name: weather_expert, support_expert, or FINISH if the task is complete."""

    return llm, system_prompt


def supervisor_node(state: SupervisorState) -> SupervisorState:
    """Supervisor decides which expert to route to"""
    llm, system_prompt = create_supervisor_llm()

    messages = [{"role": "system", "content": system_prompt}] + state["messages"]
    response = llm.invoke(messages)

    # Extract routing decision
    decision = response.content.strip().lower()

    # Determine next step
    if "weather" in decision:
        next_step = "weather_expert"
    elif "support" in decision:
        next_step = "support_expert"
    else:
        next_step = "FINISH"

    logger.info(f"Supervisor → Routing to {next_step}")

    return {"next": next_step}


def agent_node(state: MessagesState, agent, name: str):
    """Generic node for running an expert agent"""
    logger.info(f"{name} → Processing request")
    result = agent.invoke(state)
    logger.info(f"{name} → Done")

    return {
        "messages": result["messages"]
    }


def route_to_expert(state: SupervisorState) -> Literal["weather_expert", "support_expert", "__end__"]:
    """Route based on supervisor's decision"""
    if state["next"] == "FINISH":
        return END
    return state["next"]


def create_supervisor_agent():
    """Create the supervisor-based multi-agent system"""

    # Create expert agents
    weather_agent = create_weather_agent()
    support_agent = create_support_agent()

    # Create graph
    workflow = StateGraph(SupervisorState)

    # Add supervisor node
    workflow.add_node("supervisor", supervisor_node)

    # Add expert nodes
    workflow.add_node(
        "weather_expert",
        functools.partial(agent_node, agent=weather_agent, name="weather_expert")
    )
    workflow.add_node(
        "support_expert",
        functools.partial(agent_node, agent=support_agent, name="support_expert")
    )

    # Define workflow
    workflow.add_edge(START, "supervisor")
    workflow.add_conditional_edges("supervisor", route_to_expert)
    workflow.add_edge("weather_expert", END)
    workflow.add_edge("support_expert", END)

    return workflow.compile()

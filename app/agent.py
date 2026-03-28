from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL


# ---- Tools (new format) ----
@tool
def get_weather(city: str) -> str:
    """Get weather for a city"""
    return f"The weather in {city} is sunny."


@tool
def search_cases(query: str) -> str:
    """Search support cases (mock for now)"""
    return "Found some cases related to your query."


def create_agent():
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    tools = [get_weather, search_cases]

    agent = create_react_agent(
        llm,
        tools
    )

    return agent

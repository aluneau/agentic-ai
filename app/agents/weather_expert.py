from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL


@tool
def get_weather(city: str) -> str:
    """Get current weather information for a city"""
    return f"The weather in {city} is sunny."


def create_weather_agent():
    """Create an expert agent specialized in weather information"""
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    tools = [get_weather]

    agent = create_react_agent(llm, tools)

    return agent

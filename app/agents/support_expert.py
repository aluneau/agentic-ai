from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
import redis

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, REDIS_HOST, REDIS_PORT

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


@tool
def search_cases(query: str) -> str:
    """Search support cases stored in the database"""
    keys = r.keys("case:*")
    results = []

    for k in keys[:5]:
        data = r.json().get(k)
        if data:
            results.append(data)

    return str(results) if results else "No cases found."


def create_support_agent():
    """Create an expert agent specialized in support case management"""
    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    tools = [search_cases]

    agent = create_react_agent(llm, tools)

    return agent

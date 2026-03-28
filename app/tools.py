import redis
from langchain.agents import Tool
from app.config import REDIS_HOST, REDIS_PORT

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

# ---- Tool: Weather (example) ----
def get_weather(city: str) -> str:
    return f"The weather in {city} is sunny."


# ---- Tool: Redis case search ----
def search_cases(query: str) -> str:
    keys = r.keys("case:*")
    results = []

    for k in keys[:5]:  # limit for now
        data = r.json().get(k)
        if data:
            results.append(data)

    return str(results)


def get_tools():
    return [
        Tool(
            name="Weather",
            func=get_weather,
            description="Get weather information for a city"
        ),
        Tool(
            name="CaseSearch",
            func=search_cases,
            description="Search support cases stored in Redis"
        )
    ]

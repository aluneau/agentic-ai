import logging
from fastapi import FastAPI
from pydantic import BaseModel

from app.agents import create_supervisor_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI()
agent = create_supervisor_agent()


class Query(BaseModel):
    question: str


@app.post("/chat")
def chat(q: Query):
    logger.info(f"Received question: {q.question}")

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": q.question}
        ]
    })

    # Log all messages and tool calls
    for i, msg in enumerate(response["messages"]):
        msg_type = getattr(msg, 'type', 'unknown')
        logger.info(f"Message {i}: type={msg_type}")

        if hasattr(msg, 'tool_calls') and msg.tool_calls:
            for tool_call in msg.tool_calls:
                logger.info(f"  Tool call: {tool_call.get('name', 'unknown')} - Args: {tool_call.get('args', {})}")

        if msg.content:
            logger.info(f"  Content: {msg.content[:100]}...")

    # Get the last AI message that has actual content (not tool calls)
    for msg in reversed(response["messages"]):
        if hasattr(msg, 'type') and msg.type == 'ai':
            if msg.content and not (hasattr(msg, 'tool_calls') and msg.tool_calls):
                logger.info(f"Final response: {msg.content}")
                return {"response": msg.content}

    # Fallback to last message
    final_content = response["messages"][-1].content
    logger.info(f"Final response (fallback): {final_content}")
    return {"response": final_content}

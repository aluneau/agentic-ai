# Gradual Improvement Guide

Your team lead architecture is now set up as a **skeleton with placeholders**. Here's how to improve it piece by piece.

## Current Architecture

```
User Query
    ↓
1. Check Data (fetch case + Jira)
    ↓
2. Filter PII (remove customer data)
    ↓
3. Route to Experts (team lead decides)
    ↓
4a. Networking Expert ────┐
4b. Storage Expert    ────┤
4c. Security Expert   ────┼──→ 5. Synthesize (team lead combines)
4d. Automation Expert ────┘         ↓
                               Final Answer
```

---

## Improvement Roadmap

### Phase 1: Test with Placeholders (NOW)

**Goal:** Verify the workflow works end-to-end

1. Add endpoint to test:
```python
# In main.py
from app.agents.team_lead import create_team_lead_workflow

team_lead_agent = create_team_lead_workflow()

@app.post("/team-lead")
def team_lead_chat(q: Query):
    result = team_lead_agent.invoke({
        "messages": [{"role": "user", "content": q.question}]
    })
    return {"response": result["messages"][-1].content}
```

2. Test with:
```bash
curl -X POST http://localhost:8000/team-lead \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze case CASE-12345 about network timeouts"}'
```

3. Check logs to see:
   - ✓ Data fetching works
   - ✓ PII filtering works
   - ✓ Expert routing works
   - ✓ Experts get consulted
   - ✓ Synthesis happens

---

### Phase 2: Improve One Tool at a Time

Pick ONE placeholder tool and make it real. Don't do all at once!

#### Example: Make `fetch_case_data` real

**Before (placeholder):**
```python
@tool
def fetch_case_data(case_id: str) -> dict:
    return {"case_id": case_id, "title": "Network issue", ...}
```

**After (real Redis):**
```python
@tool
def fetch_case_data(case_id: str) -> dict:
    """Fetch case data from Redis"""
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    data = r.json().get(f"case:{case_id}")
    if not data:
        return {"error": "Case not found"}
    return data
```

**Test:** Ensure workflow still works, now with real data.

---

### Phase 3: Add Real RAG/MCP

Replace placeholder knowledge tools one by one.

#### Option A: Add RAG with Vector Store

```python
from langchain.vectorstores import Chroma
from langchain.embeddings import OllamaEmbeddings

# Load your knowledge base
embeddings = OllamaEmbeddings(model="nomic-embed-text")
vectorstore = Chroma(
    persist_directory="./data/networking_kb",
    embedding_function=embeddings
)

@tool
def get_networking_knowledge(query: str) -> str:
    """RAG for networking knowledge"""
    docs = vectorstore.similarity_search(query, k=3)
    return "\n\n".join([doc.page_content for doc in docs])
```

#### Option B: Add MCP Server

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@tool
async def get_networking_knowledge(query: str) -> str:
    """MCP for networking knowledge"""
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_servers/networking_kb_server.py"]
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            result = await session.call_tool("search_kb", {"query": query})
            return result.content[0].text
```

---

### Phase 4: Improve Expert Agents

Add better prompts and more tools to each expert.

**Before:**
```python
def create_networking_expert():
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[get_networking_knowledge],
        prompt="You are a networking expert."
    )
```

**After:**
```python
@tool
def check_firewall_rules(config: str) -> str:
    """Validate firewall configuration"""
    # Add real validation logic
    return "Firewall analysis results..."

@tool
def test_network_connectivity(endpoints: list[str]) -> str:
    """Test connectivity between endpoints"""
    # Add real network tests
    return "Connectivity test results..."

def create_networking_expert():
    llm = ChatOllama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL)
    return create_react_agent(
        llm,
        tools=[
            get_networking_knowledge,
            check_firewall_rules,
            test_network_connectivity
        ],
        prompt="""You are a senior networking expert with deep knowledge of:
- TCP/IP, routing, and firewall configurations
- Network troubleshooting methodologies
- Cloud networking (AWS, Azure, GCP)

When analyzing issues:
1. Search the knowledge base first
2. Validate configurations
3. Test connectivity
4. Provide specific, actionable recommendations
"""
    )
```

---

### Phase 5: Improve PII Filtering

Replace simple filtering with proper detection.

```python
# Install: pip install presidio-analyzer presidio-anonymizer

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

def filter_pii_node(state: TeamLeadState) -> TeamLeadState:
    """Filter PII using Presidio"""
    case_data = fetch_case_data.invoke({"case_id": state["case_id"]})

    text = str(case_data)
    results = analyzer.analyze(text=text, language='en')
    anonymized = anonymizer.anonymize(text=text, analyzer_results=results)

    # Parse back to dict
    filtered = eval(anonymized.text)  # Or use proper JSON parsing

    return {"filtered_data": filtered}
```

---

### Phase 6: Add Human-in-the-Loop

Add checkpoints for approval.

```python
from langgraph.checkpoint.memory import MemorySaver

# Add checkpointer when compiling
def create_team_lead_workflow():
    workflow = StateGraph(TeamLeadState)
    # ... add all nodes ...

    # Add interrupt before synthesis for review
    workflow.add_node("synthesize", synthesize_node)

    return workflow.compile(
        checkpointer=MemorySaver(),
        interrupt_before=["synthesize"]  # Stop here for review
    )

# In your endpoint
@app.post("/team-lead")
def team_lead_chat(q: Query):
    config = {"configurable": {"thread_id": "123"}}

    # First run - stops at interrupt
    result = team_lead_agent.invoke(
        {"messages": [{"role": "user", "content": q.question}]},
        config
    )

    # Return for human review
    return {
        "status": "awaiting_approval",
        "expert_consultations": result.get("expert_consultations"),
        "thread_id": "123"
    }

@app.post("/team-lead/approve")
def approve_recommendation(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}

    # Resume from checkpoint
    result = team_lead_agent.invoke(None, config)
    return {"response": result["messages"][-1].content}
```

---

### Phase 7: Add Observability

Track what's happening in production.

```python
# Add LangSmith tracing
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "your-key"

# Or custom logging
def networking_expert_node(state: TeamLeadState) -> TeamLeadState:
    start_time = time.time()

    agent = create_networking_expert()
    result = agent.invoke(...)

    duration = time.time() - start_time

    # Log metrics
    logger.info(f"[Metrics] NetworkingExpert took {duration:.2f}s")

    # Store metrics
    metrics_db.record({
        "agent": "networking_expert",
        "duration": duration,
        "case_id": state["case_id"]
    })

    return {"expert_consultations": consultations}
```

---

## Recommended Order

1. ✅ **Phase 1** - Test skeleton (you're here!)
2. 🔄 **Phase 2** - Replace `fetch_case_data` with real Redis
3. 🔄 **Phase 2** - Replace `fetch_jira_state` with real Jira API
4. 🔄 **Phase 3** - Add one RAG/MCP (start with networking)
5. 🔄 **Phase 4** - Improve one expert (networking) with better prompts
6. 🔄 **Phase 3** - Add remaining RAG/MCP integrations
7. 🔄 **Phase 5** - Add proper PII filtering
8. 🔄 **Phase 6** - Add human-in-the-loop if needed
9. 🔄 **Phase 7** - Add monitoring and observability

---

## Testing Each Phase

After each improvement:

1. **Unit test** the tool/agent in isolation
2. **Integration test** the full workflow
3. **Check logs** to verify behavior
4. **Commit** before moving to next phase

---

## Key Principle

**Don't improve everything at once!**

Each phase should:
- ✅ Work end-to-end
- ✅ Be testable
- ✅ Be committable

This way you always have a working system, even while improving it.

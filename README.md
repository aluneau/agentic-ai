# Multi-Agent Support Case Analysis System

A LangGraph-based multi-agent system for analyzing support cases with specialized technical experts.

## Architecture

```
User Query
    ↓
Team Lead Agent
    ├─ 1. Check case & Jira data
    ├─ 2. Filter PII/customer data
    ├─ 3. Route to technical experts
    ↓
Technical Experts (parallel)
    ├─ Networking Expert (+ RAG/MCP)
    ├─ Storage Expert (+ RAG/MCP)
    ├─ Security Expert (+ RAG/MCP)
    └─ Automation Expert (+ RAG/MCP)
    ↓
Team Lead Agent
    └─ 4. Synthesize recommendations
    ↓
Final Analysis
```

## Current Status

**Phase: Skeleton with Placeholders** ✅

All tools and agents are implemented with placeholder responses. The workflow is functional end-to-end and ready for gradual improvement.

## Project Structure

```
app/
├── main.py              # FastAPI app with /analyze endpoint
├── config.py            # Configuration (Ollama, Redis)
└── agents/
    ├── __init__.py      # Exports
    └── team_lead.py     # Complete multi-agent workflow
```

## Setup

```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Ollama
ollama serve

# Start Redis (optional - needed for real case data)
redis-server --port 6380
```

## API

### POST /analyze

Analyze a support case using the team lead workflow.

**Request:**
```json
{
  "question": "Analyze case CASE-12345 about network timeouts"
}
```

**Response:**
```json
{
  "response": "Final synthesized recommendation...",
  "case_id": "CASE-12345",
  "experts_consulted": ["networking", "security"]
}
```

## Running

```bash
uvicorn app.main:app --reload
```

## Testing

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze case CASE-12345"}'
```

Check logs to see the workflow in action:
- Data fetching
- PII filtering
- Expert routing
- Expert consultations
- Synthesis

## Next Steps

See `GRADUAL_IMPROVEMENT_GUIDE.md` for how to improve each component step by step.

**Recommended order:**
1. ✅ Test skeleton (current phase)
2. Replace `fetch_case_data` with real Redis/API
3. Replace `fetch_jira_state` with real Jira API
4. Add RAG/MCP for one expert (start with networking)
5. Improve expert prompts and add more tools
6. Add proper PII detection (Presidio)
7. Add human-in-the-loop checkpoints
8. Add observability/monitoring

## Documentation

- `SUPERVISOR_PATTERNS.md` - Comparison of LangGraph vs tool-based patterns
- `GRADUAL_IMPROVEMENT_GUIDE.md` - Step-by-step improvement roadmap
- `app/agents/team_lead.py` - Implementation with detailed comments

## Why This Architecture?

This uses **LangGraph manual routing** (not simple tool-based) because the workflow requires:
- Multi-step sequential flow
- Parallel expert consultation
- Data transformation (PII filtering)
- State management across steps
- Final synthesis of multiple inputs

See `SUPERVISOR_PATTERNS.md` for when to use each pattern.

---

Assisted by AI

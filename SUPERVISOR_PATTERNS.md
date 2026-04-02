# Supervisor Patterns: Manual Routing vs Tool-Based

## Two Ways to Build a Supervisor

### Approach 1: Manual Routing with LangGraph Nodes

```python
# Supervisor is a node that explicitly routes to other nodes
def supervisor_node(state):
    llm = ChatOllama(...)
    response = llm.invoke("Which expert: weather or support?")

    # Parse response manually
    if "weather" in response.content:
        return {"next": "weather_expert"}
    elif "support" in response.content:
        return {"next": "support_expert"}

# Build graph with conditional edges
workflow = StateGraph(...)
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("weather_expert", weather_agent_node)
workflow.add_node("support_expert", support_agent_node)
workflow.add_conditional_edges("supervisor", route_function)
```

**Flow:**
```
User → Supervisor Node → Parse text → Route to Agent Node → Tool
```

### Approach 2: Tool-Based Supervisor (Recommended by LangChain)

```python
# Supervisor is an agent that uses tools
# Each tool wraps a sub-agent

@tool
def get_weather(request: str) -> str:
    """Get weather information"""
    result = weather_agent.invoke({"messages": [...]})
    return result["messages"][-1].content

supervisor = create_react_agent(
    llm,
    tools=[get_weather, search_cases]  # Tools wrap agents
)
```

**Flow:**
```
User → Supervisor Agent → Pick tool (via function calling) → Tool invokes Sub-Agent → Sub-Agent uses real tools
```

---

## Detailed Comparison

| Aspect | Manual Routing | Tool-Based |
|--------|---------------|------------|
| **Routing mechanism** | Parse LLM text output | LLM function calling |
| **Code complexity** | More (custom routing logic) | Less (built-in tool selection) |
| **Reliability** | Manual parsing can fail | Function calling is structured |
| **Graph structure** | Explicit nodes & edges | Implicit (via tool calls) |
| **Debugging** | See routing decisions clearly | Tool calls in message history |
| **Flexibility** | Full control over flow | Limited to tool call patterns |
| **State management** | Custom state schemas | Standard message state |
| **Human-in-the-loop** | Easier to add checkpoints | Requires middleware |

---

## When to Use Manual Routing

### ✅ Good for:

1. **Complex workflows with multiple steps**
   - Agent A → Agent B → Agent C (sequential)
   - Conditional loops (try expert, if fails → escalate)
   - Parallel execution of multiple agents

2. **When you need explicit control**
   - Custom routing logic beyond "pick one tool"
   - State transformations between agents
   - Conditional flows based on agent outputs

3. **Multi-turn agent conversations**
   - Agents need to collaborate (not just supervisor → agent)
   - Handoffs between agents (agent decides to transfer)

4. **Human-in-the-loop checkpoints**
   - Approval gates between agent steps
   - Review before executing certain paths

### Example use case:
```
User question → Research Agent → (if needs clarification) → Clarification Agent
                              → (if ready) → Writing Agent → Review Agent
```

---

## When to Use Tool-Based Supervisor

### ✅ Good for:

1. **Simple domain partitioning**
   - "Route weather questions to weather expert"
   - "Route support questions to support expert"
   - One expert handles, returns answer

2. **Independent expert domains**
   - Experts don't need to talk to each other
   - No sequential dependencies
   - Each expert is self-contained

3. **Rapid prototyping**
   - Less boilerplate code
   - Easier to add new experts (just add tool)
   - Standard patterns

4. **When LLM tool calling is reliable**
   - Clear tool descriptions
   - Distinct domains
   - Modern models with good function calling

### Example use case:
```
User question → Supervisor picks ONE expert → Expert answers
              (weather, support, sales, etc.)
```

---

## Is Tool-Based Always Better?

### NO - It depends on your requirements

**Tool-based is simpler** when you have:
- Clear, separate domains
- Single-step "route → answer" flow
- No agent-to-agent communication needed

**Manual routing is necessary** when you need:
- Multi-step agent workflows
- Complex conditional logic
- Agents that collaborate or hand off work
- Custom state beyond messages

---

## Real-World Decision Guide

### Choose Tool-Based if:
```
✓ "I need a customer service bot with weather, support, and FAQ experts"
✓ "Each domain is independent"
✓ "Supervisor just routes to the right expert"
```

### Choose Manual Routing if:
```
✓ "Agent A researches, Agent B writes, Agent C reviews, Agent D publishes"
✓ "Agents need to pass work between each other"
✓ "Flow depends on previous agent outputs"
✓ "I need approval checkpoints"
```

---

## Hybrid Approach

You can combine both! Use manual routing for high-level orchestration, and tool-based agents as the nodes:

```python
# High-level workflow with manual routing
workflow = StateGraph(...)

# But each node is a tool-based agent
research_agent = create_react_agent(llm, tools=[search, scrape])
writing_agent = create_react_agent(llm, tools=[draft, format])

workflow.add_node("research", research_agent)
workflow.add_node("writing", writing_agent)
workflow.add_conditional_edges("research", check_if_ready)
```

---

## Bottom Line

**LangChain recommends tool-based** because:
- Most use cases fit the "route to expert" pattern
- Less code = fewer bugs
- Tool calling is getting very reliable
- Easier to maintain

**But manual routing still has its place** for:
- Complex multi-agent workflows
- Custom orchestration logic
- Advanced state management

**Your current app** (weather + support routing) is a perfect fit for the tool-based approach. If you later need agents to collaborate in sequences, switch to manual routing.

---

## Migration Path

If you start with tool-based and outgrow it:

1. Keep your expert agents (they're already modular)
2. Build a LangGraph workflow
3. Use your experts as nodes in the graph
4. Add custom routing logic

The experts stay the same - you just change how they're orchestrated.

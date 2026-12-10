# 03 · Handoff

Agents pass control to each other based on the conversation. Only one agent is active at a time, and
the customer talks to whoever currently owns the conversation.

**Zava scenario:** customer service. A triage agent routes the customer to orders, returns or
product advice. Specialists can hand off directly to each other.

```mermaid
flowchart LR
    C([Customer]) <--> T[triage]
    T --> O[orders] & R[returns] & P[product_advice] & F[refunds]
    O <--> R
    F -. issue_refund .-> S{{supervisor approval}}
```

## Samples

| File | What it shows |
|---|---|
| [`basic.py`](basic.py) | Interactive chat: triage → specialists, with tools for order lookup and return labels |
| [`tool_approval.py`](tool_approval.py) | Adds a refunds agent whose `issue_refund` tool needs a supervisor's approval |

The team, its tools and the simulated order data live in [`support_team.py`](support_team.py).

```powershell
uv run samples/03_handoff/basic.py
uv run samples/03_handoff/tool_approval.py
```

Both samples are interactive. Press Enter on an empty line to end the chat.

## Key APIs

- `HandoffBuilder(participants=[...]).with_start_agent(triage)`: every agent gets a
  `handoff_to_<name>` tool for every other agent (mesh). Use `.add_handoff(source, [targets])` to
  restrict the routes.
- `description=` on an agent becomes the description of its handoff tool, which is how the others
  decide where to route.
- `require_per_service_call_history_persistence=True` is required on every participant.
- `HandoffAgentUserRequest`: emitted when an agent replies without handing off. Answer with
  `create_response(text)` or end the conversation with `terminate()`.
- `@tool(approval_mode="always_require")`: the call surfaces as a `function_approval_request`.
  Answer with `request.to_function_approval_response(approved=True | False)`.
- Not shown here: `termination_condition=` to end automatically, and `.with_autonomous_mode()` to let
  agents work without returning to the user.

## Docs

- [Handoff orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Official samples](https://github.com/microsoft/agent-framework/tree/main/python/samples/03-workflows/orchestrations)

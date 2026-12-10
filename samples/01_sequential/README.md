# 01 · Sequential

Agents run one after another in a fixed order. Each step builds on the previous one.

**Zava scenario:** launch copy for a new cordless drill. A copywriter drafts it, a brand reviewer
polishes it, and a localizer translates it into German.

```mermaid
flowchart LR
    U([Product brief]) --> C[copywriter] --> B[brand_reviewer] --> L[localizer] --> O([German copy])
```

## Samples

| File | What it shows |
|---|---|
| [`basic.py`](basic.py) | Pipeline with streamed intermediate and final output |
| [`request_info.py`](request_info.py) | Human review after `brand_reviewer`: approve or send feedback |

```powershell
uv run samples/01_sequential/basic.py
uv run samples/01_sequential/request_info.py
```

## Key APIs

- `SequentialBuilder(participants=[...])`: builds the pipeline in list order.
- `chain_only_agent_responses=True`: each agent receives only the previous agent's reply, not the
  full conversation.
- `ensure_trailing_user_turn=True`: appends a user turn so the next model treats the handed-over
  reply as work to do. Without it, agents sometimes ask for the input again.
- `intermediate_output_from=[...]`: also streams output from earlier steps, not only the last one.
- `.with_request_info(agents=["brand_reviewer"])`: pauses after that agent and emits a request.
  Reply with `AgentRequestInfoResponse.approve()` or `AgentRequestInfoResponse.from_strings([...])`.

## Docs

- [Sequential orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/sequential)
- [Official sample](https://github.com/microsoft/agent-framework/tree/main/python/samples/03-workflows/orchestrations)

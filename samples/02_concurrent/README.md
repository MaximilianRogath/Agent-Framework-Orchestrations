# 02 · Concurrent

All agents get the same input and run in parallel. An aggregator collects their results.

**Zava scenario:** "Zava MowPass", a cordless lawn mower as a monthly subscription. Pricing,
sustainability and legal assess the idea at the same time.

```mermaid
flowchart LR
    I([Product idea]) --> P[pricing] & S[sustainability] & L[legal]
    P & S & L --> A{{aggregator}} --> O([Result])
```

## Samples

| File | What it shows |
|---|---|
| [`basic.py`](basic.py) | Default aggregator: one `AgentResponse` with every expert's reply |
| [`custom_aggregator.py`](custom_aggregator.py) | Custom aggregator: a `decision_lead` agent turns the assessments into a go/no-go recommendation |
| [`request_info.py`](request_info.py) | Human review of each assessment before the decision is made |

The experts, the `decision_lead` and the product idea live in [`experts.py`](experts.py).

```powershell
uv run samples/02_concurrent/basic.py
uv run samples/02_concurrent/custom_aggregator.py
uv run samples/02_concurrent/request_info.py
```

## Key APIs

- `ConcurrentBuilder(participants=[...])`: fans the input out to every participant and fans their
  results back in.
- `.with_aggregator(callback)`: replaces the default aggregator. The callback receives
  `list[AgentExecutorResponse]` (one per participant, with `executor_id` and `agent_response`), and
  its return value becomes the workflow output.
- `.with_request_info()`: pauses after every agent (or only those passed via `agents=[...]`). Reply
  with `AgentRequestInfoResponse.approve()` or `AgentRequestInfoResponse.from_strings([...])`; with
  guidance, that agent revises its answer before aggregation.

## Docs

- [Concurrent orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/concurrent)
- [Official samples](https://github.com/microsoft/agent-framework/tree/main/python/samples/03-workflows/orchestrations)

# 04 · Group Chat

All agents share one conversation. A central orchestrator decides before every turn who speaks next
and when the conversation ends. Here that orchestrator is itself an agent: the manager.

**Zava scenario:** campaign workshop for the spring launch "Garden Start". The creative proposes an
idea, the critic challenges it, and they iterate until the critic approves. The planner then turns
the idea into a brief with budget split and KPIs.

```mermaid
flowchart LR
    M{{manager}} -- picks next speaker --> C[creative] & K[critic] & P[planner]
    C & K & P --> H[(shared conversation)]
    H --> M
    P -. request_info .-> L([marketing lead])
```

## Samples

| File | What it shows |
|---|---|
| [`basic.py`](basic.py) | The manager moderates the workshop; every turn is streamed with the speaker's name |
| [`request_info.py`](request_info.py) | The marketing lead reviews the planner's brief and can send feedback before the workshop ends |

The team, the manager and the campaign brief live in [`campaign_team.py`](campaign_team.py).

```powershell
uv run samples/04_group_chat/basic.py
uv run samples/04_group_chat/request_info.py
```

In `request_info.py`, press Enter to approve the brief or type feedback for the planner.

## Key APIs

- `GroupChatBuilder(participants=[...], orchestrator_agent=manager)`: before every turn the manager
  returns a structured decision (`next_speaker`, `terminate`, `final_message`). The model must
  support structured output.
- `max_rounds=`: hard limit on turns, in case the manager doesn't end the conversation itself.
- `intermediate_output_from=[...]`: streams the turns of these participants as `intermediate` events.
- `.with_request_info(agents=[planner])`: pauses after the planner's turn and emits a `request_info`
  event with an `AgentExecutorResponse`. Answer with `AgentRequestInfoResponse.approve()` or
  `AgentRequestInfoResponse.from_strings([feedback])`.
- Not shown here: `selection_func=` to pick the next speaker with plain Python instead of an agent,
  and `termination_condition=` to end the conversation based on its messages.

## Docs

- [Group Chat orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/group-chat)
- [Official samples](https://github.com/microsoft/agent-framework/tree/main/python/samples/03-workflows/orchestrations)

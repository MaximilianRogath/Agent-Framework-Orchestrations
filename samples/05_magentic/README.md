# 05 · Magentic

Like Group Chat, but with a manager that plans. Before anyone acts, the manager writes a fact sheet
and a plan. It then delegates step by step and, after every turn, updates a progress ledger: is the
task done, is the team making progress, who acts next. If the team stalls, the manager replans. Use
it for open-ended tasks where the path to the solution isn't known in advance.

**Zava scenario:** site selection for the next store in the Munich area. A researcher retrieves the
site survey and Zava's store benchmarks with tools, an analyst calculates revenue, operating profit
and payback with the code interpreter, and the manager recommends one of three sites.

```mermaid
flowchart LR
    T([task]) --> M{{manager<br/>facts + plan}}
    M -. plan review .-> E([expansion lead])
    M -- delegates --> R[researcher] & A[analyst]
    R & A -- progress ledger --> M
    M --> F([recommendation])
```

## Samples

| File | What it shows |
|---|---|
| [`basic.py`](basic.py) | The manager prints its plan, then the team's turns and the final recommendation are streamed |
| [`plan_review.py`](plan_review.py) | The expansion lead approves the plan or sends feedback before the team starts |

The team, its tools and the simulated site data live in [`site_team.py`](site_team.py).

```powershell
uv run samples/05_magentic/basic.py
uv run samples/05_magentic/plan_review.py
```

In `plan_review.py`, press Enter to approve the plan or type feedback, for example *"Also show what
happens if one more competitor opens near each site."*

## Key APIs

- `MagenticBuilder(participants=[...], manager_agent=manager)`: wraps the agent in the standard
  Magentic-One manager. Its planning and ledger prompts can be replaced via the `task_ledger_*`,
  `progress_ledger_prompt` and `final_answer_prompt` parameters.
- `max_round_count`, `max_stall_count`, `max_reset_count`: limits for turns, turns without progress
  before replanning, and replans.
- `intermediate_output_from=[...]`: streams the participants' turns as `intermediate` events; the
  manager's final answer is the `output` event.
- `magentic_orchestrator` events: `PLAN_CREATED`, `REPLANNED` and `PROGRESS_LEDGER_UPDATED`.
- `enable_plan_review=True`: emits a `MagenticPlanReviewRequest` after every (re)plan. Answer with
  `request.approve()` or `request.revise(feedback)`.
- The task defines what "done" means. The more precisely it scopes the work, the fewer rounds the
  manager spends looking for information that doesn't exist.

## Docs

- [Magentic orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic)
- [Official samples](https://github.com/microsoft/agent-framework/tree/main/python/samples/03-workflows/orchestrations)

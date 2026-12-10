# Zava Agent Orchestrations

> Last updated: 2026-12-10

Runnable Python samples for the five multi-agent orchestration patterns in [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/overview/). All samples follow one story: **Zava**, a fictional home-improvement retailer, uses teams of AI agents for everyday business tasks, from writing product copy to choosing the site for a new store.

Every sample uses the official orchestration builders in `agent_framework.orchestrations` and runs against a real model in Microsoft Foundry. The examples are our own; for API details, each section links to the official documentation.

## Background

### Agents and workflows

An **agent** uses a large language model to understand a request, call tools and produce an answer. A **workflow** connects several agents (and plain functions) along an explicit execution path, so you control which step runs when.

The documentation gives a simple rule of thumb: use a single agent for open-ended or conversational tasks, and a workflow when a process has well-defined steps or several agents must coordinate. And if a plain function can do the job, write the function instead of using an agent.

Source: [Agent Framework overview - When to use agents vs workflows](https://learn.microsoft.com/agent-framework/overview/#when-to-use-agents-vs-workflows)

### Orchestrations

Wiring agents into a workflow by hand works, but many multi-agent setups follow the same few shapes. Agent Framework ships these shapes as ready-made **orchestrations**: you pass in your agents, and the builder creates the workflow for you.

Source: [Workflow orchestrations in Agent Framework](https://learn.microsoft.com/agent-framework/workflows/orchestrations/)

Agent Framework is the successor of Semantic Kernel and AutoGen. The Magentic pattern, for example, is based on AutoGen's Magentic-One system.

Source: [Agent Framework overview - Why Agent Framework?](https://learn.microsoft.com/agent-framework/overview/#why-agent-framework)

## The five patterns

| # | Pattern | Zava scenario | Sample |
|---|---------|---------------|--------|
| 1 | [Sequential](https://learn.microsoft.com/agent-framework/workflows/orchestrations/sequential) | Product launch copy: copywriter → brand reviewer → German localizer | [`samples/01_sequential`](samples/01_sequential) |
| 2 | [Concurrent](https://learn.microsoft.com/agent-framework/workflows/orchestrations/concurrent) | Product idea check: pricing, sustainability and legal assess in parallel | [`samples/02_concurrent`](samples/02_concurrent) |
| 3 | [Handoff](https://learn.microsoft.com/agent-framework/workflows/orchestrations/handoff) | Customer service: triage routes to orders, returns, product advice; refunds need approval | [`samples/03_handoff`](samples/03_handoff) |
| 4 | [Group Chat](https://learn.microsoft.com/agent-framework/workflows/orchestrations/group-chat) | Campaign workshop: a manager moderates creative, critic and planner | [`samples/04_group_chat`](samples/04_group_chat) |
| 5 | [Magentic](https://learn.microsoft.com/agent-framework/workflows/orchestrations/magentic) | Store site selection: a planning manager steers a researcher and an analyst | [`samples/05_magentic`](samples/05_magentic) |

### 1. Sequential: a pipeline

Agents work one after another, like an assembly line. Each agent receives the result of the previous one and builds on it. This fits tasks with clear stages, such as drafting, reviewing and translating a text.

By default, each agent sees the previous agent's full conversation. You can configure the pipeline so that each agent receives only the previous agent's answer. The Zava sample does this.

Source: [Sequential orchestration](https://learn.microsoft.com/agent-framework/workflows/orchestrations/sequential)

### 2. Concurrent: many opinions at once

All agents receive the same input and work in parallel, independently of each other. Their results are then collected and merged. This fits whenever different perspectives on the same question are valuable.

In the Zava sample, three experts assess a product idea at the same time. A variant lets a decision agent merge their views into one recommendation.

Source: [Concurrent orchestration](https://learn.microsoft.com/agent-framework/workflows/orchestrations/concurrent)

### 3. Handoff: passing the conversation on

There is no central coordinator. Each agent decides on its own when to hand the conversation to a colleague with the right expertise, and the receiving agent takes full ownership, including the conversation so far. This is the typical shape of customer support.

Handoff differs from "agents as tools": there, a main agent delegates subtasks to other agents and keeps control.

Source: [Handoff orchestration](https://learn.microsoft.com/agent-framework/workflows/orchestrations/handoff)

### 4. Group Chat: a moderated discussion

Several agents share one conversation, and an orchestrator in the middle decides who speaks next. Every agent sees the full history, so ideas can be refined over several rounds. Speaker selection can be a simple rule (such as round-robin) or a manager agent.

In the Zava sample, a manager agent moderates the workshop and decides when the result is good enough.

Source: [Group Chat orchestration](https://learn.microsoft.com/agent-framework/workflows/orchestrations/group-chat)

### 5. Magentic: a manager with a plan

Magentic is built for open-ended tasks where the solution path is not known in advance. A manager agent first creates a plan. It then delegates steps to specialized agents, tracks progress and adjusts the plan when the team gets stuck. Architecturally it is a group chat with a much stronger, planning manager.

The documentation recommends Group Chat when you don't need that planning. The Zava sample uses Magentic for a site selection that requires research and calculation.

Source: [Magentic orchestration](https://learn.microsoft.com/agent-framework/workflows/orchestrations/magentic)

### Which pattern should I use?

| If your task... | Use |
|---|---|
| has fixed steps that build on each other | Sequential |
| benefits from several independent opinions on the same input | Concurrent |
| needs to route a conversation to the right specialist | Handoff |
| improves through discussion and feedback rounds | Group Chat |
| is open-ended and needs planning, research and computation | Magentic |

## Human in the loop

Agents should not make every decision alone. Orchestrations can pause and wait for a human before they continue. Under the hood, the workflow sends a request out and resumes when the response arrives.

Every pattern in this repo has a sample with a human checkpoint:

| Sample | What the human does |
|---|---|
| [`01_sequential/request_info.py`](samples/01_sequential/request_info.py) | Reviews the copy before it is localized |
| [`02_concurrent/request_info.py`](samples/02_concurrent/request_info.py) | Reviews each expert's assessment |
| [`03_handoff/tool_approval.py`](samples/03_handoff/tool_approval.py) | Approves or rejects a refund before the tool runs |
| [`04_group_chat/request_info.py`](samples/04_group_chat/request_info.py) | Gives feedback on the planner's campaign brief |
| [`05_magentic/plan_review.py`](samples/05_magentic/plan_review.py) | Approves or revises the manager's plan |

Sources: [Human-in-the-loop](https://learn.microsoft.com/agent-framework/workflows/human-in-the-loop), [Workflow orchestrations](https://learn.microsoft.com/agent-framework/workflows/orchestrations/)

## Prerequisites

- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- A [Microsoft Foundry](https://learn.microsoft.com/azure/ai-foundry/) project with a chat model deployment
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), signed in with `az login` (the samples use keyless authentication)

## Setup

```bash
uv sync
cp .env.example .env   # then fill in your project endpoint and model deployment
```

```env
FOUNDRY_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
FOUNDRY_MODEL=<deployment-name>
```

## Run a sample

```bash
uv run samples/01_sequential/basic.py
```

A good path through the repo: start with `basic.py` in each folder, then try its human-in-the-loop variant. Each folder's README explains the scenario and what to look for in the output.

## Repository layout

```
src/zava/client.py      # FoundryChatClient shared by all samples
src/zava/streaming.py   # helper for printing streamed agent output
samples/<pattern>/      # one folder per pattern: basic.py, a human-in-the-loop variant,
                        # a shared scenario module and its own README
```

## License

MIT, see [LICENSE](LICENSE).
# Zava Agent Orchestrations

> Last updated: 2026-12-10

Multi-agent orchestration patterns with [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/workflows/orchestrations/), told through **Zava**, a fictional home-improvement retailer.

Each sample is a small, runnable Python script built on the official orchestration builders in `agent_framework.orchestrations`.

| # | Pattern | Zava scenario | Sample |
|---|---------|---------------|--------|
| 1 | [Sequential](https://learn.microsoft.com/agent-framework/workflows/orchestrations/sequential) | Product launch copy: copywriter → brand reviewer → German localizer | [`samples/01_sequential`](samples/01_sequential) |
| 2 | [Concurrent](https://learn.microsoft.com/agent-framework/workflows/orchestrations/concurrent) | Product idea check: pricing, sustainability and legal assess in parallel | [`samples/02_concurrent`](samples/02_concurrent) |
| 3 | [Handoff](https://learn.microsoft.com/agent-framework/workflows/orchestrations/handoff) | Customer service: triage routes to orders, returns, product advice; refunds need approval | [`samples/03_handoff`](samples/03_handoff) |
| 4 | [Group Chat](https://learn.microsoft.com/agent-framework/workflows/orchestrations/group-chat) | Campaign workshop: a manager moderates creative, critic and planner | [`samples/04_group_chat`](samples/04_group_chat) |
| 5 | [Magentic](https://learn.microsoft.com/agent-framework/workflows/orchestrations/magentic) | Store site selection: a planning manager steers a researcher and an analyst | [`samples/05_magentic`](samples/05_magentic) |

## Prerequisites

- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- A [Microsoft Foundry](https://learn.microsoft.com/azure/ai-foundry/) project with a chat model deployment
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), signed in with `az login`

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

## Repository layout

```
src/zava/client.py   # FoundryChatClient shared by all samples
samples/<pattern>/   # one folder per orchestration pattern, each with its own README
```

## License

MIT, see [LICENSE](LICENSE).

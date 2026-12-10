"""Magentic orchestration: a manager plans and steers the site selection for Zava's next store.

    task -> manager (facts + plan) -> researcher | analyst -> ... -> recommendation

The manager first writes a fact sheet and a plan. It then delegates step by step and, after every
turn, updates a progress ledger: is the task done, is the team making progress, who acts next.
If the team stalls, the manager replans.

Run:
    uv run samples/05_magentic/basic.py
"""

import asyncio

from agent_framework import AgentResponseUpdate
from agent_framework.orchestrations import MagenticBuilder, MagenticOrchestratorEventType
from site_team import TASK, create_manager, create_site_team

from zava import delta_text, get_chat_client


async def main() -> None:
    """Run the site selection and stream the manager's plan and progress."""
    client = get_chat_client()
    team = create_site_team(client)

    workflow = MagenticBuilder(
        participants=team,
        manager_agent=create_manager(client),
        intermediate_output_from=team,
        max_round_count=10,
        max_stall_count=3,
        max_reset_count=2,
    ).build()

    last_author: str | None = None
    async for event in workflow.run(TASK, stream=True):
        if event.type == "magentic_orchestrator" and event.data.event_type in (
            MagenticOrchestratorEventType.PLAN_CREATED,
            MagenticOrchestratorEventType.REPLANNED,
        ):
            print(f"\n[manager: {event.data.event_type.value}]\n{event.data.content.text}")
            last_author = None
        elif event.type in ("intermediate", "output") and isinstance(event.data, AgentResponseUpdate):
            text = delta_text(event.data)
            if not text:
                continue
            author = event.data.author_name or event.executor_id
            if author != last_author:
                label = "FINAL" if event.type == "output" else "step"
                print(f"\n\n[{label}] {author}\n")
                last_author = author
            print(text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())

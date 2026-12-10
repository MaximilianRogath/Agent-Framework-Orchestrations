"""Group chat orchestration with an agent manager: a campaign workshop.

    manager --picks--> creative | critic | planner --> campaign brief

All participants share one conversation. Before every turn the manager agent reads it and returns a
structured decision: who speaks next, or whether to end. Here it lets creative and critic iterate
until the critic approves, then asks the planner for the brief.

Run:
    uv run samples/04_group_chat/basic.py
"""

import asyncio

from agent_framework import AgentResponseUpdate
from agent_framework.orchestrations import GroupChatBuilder
from campaign_team import CAMPAIGN_BRIEF, create_campaign_team, create_manager

from zava import delta_text, get_chat_client


async def main() -> None:
    """Run the campaign workshop moderated by the manager agent."""
    client = get_chat_client()
    participants = create_campaign_team(client)

    workflow = GroupChatBuilder(
        participants=participants,
        orchestrator_agent=create_manager(client),
        max_rounds=8,
        intermediate_output_from=participants,
    ).build()

    last_author: str | None = None
    async for event in workflow.run(CAMPAIGN_BRIEF, stream=True):
        if event.type in ("intermediate", "output") and isinstance(event.data, AgentResponseUpdate):
            text = delta_text(event.data)
            if not text:
                continue
            if event.data.author_name != last_author:
                print(f"\n\n[{event.data.author_name}]\n")
                last_author = event.data.author_name
            print(text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())

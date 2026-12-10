"""Group chat orchestration with human-in-the-loop: review the campaign brief before the workshop ends.

    manager --picks--> creative | critic | planner -> [marketing lead]

`.with_request_info(agents=[planner])` pauses only after the planner has spoken. The marketing lead
approves the brief or sends feedback; with feedback, the planner revises its brief and the workflow
pauses again. Creative and critic run without interruption and are streamed as they talk.

Run:
    uv run samples/04_group_chat/request_info.py
"""

import asyncio
from collections.abc import AsyncIterable

from agent_framework import AgentExecutorResponse, AgentResponseUpdate, WorkflowEvent
from agent_framework.orchestrations import AgentRequestInfoResponse, GroupChatBuilder
from campaign_team import CAMPAIGN_BRIEF, create_campaign_team, create_manager

from zava import delta_text, get_chat_client


async def handle_events(stream: AsyncIterable[WorkflowEvent]) -> dict[str, AgentRequestInfoResponse] | None:
    """Stream the discussion and collect the marketing lead's decision on the brief."""
    pending: dict[str, AgentExecutorResponse] = {}
    last_author: str | None = None
    async for event in stream:
        if event.type == "request_info" and isinstance(event.data, AgentExecutorResponse):
            pending[event.request_id] = event.data
        elif event.type in ("intermediate", "output") and isinstance(event.data, AgentResponseUpdate):
            text = delta_text(event.data)
            if not text:
                continue
            if event.data.author_name != last_author:
                print(f"\n\n[{event.data.author_name}]\n")
                last_author = event.data.author_name
            print(text, end="", flush=True)
    print()

    responses: dict[str, AgentRequestInfoResponse] = {}
    for request_id, brief in pending.items():
        print(f"\n--- Brief by {brief.executor_id} ---\n{brief.agent_response.text}\n")
        feedback = input("Marketing lead: press Enter to approve, or type feedback: ").strip()
        if feedback:
            responses[request_id] = AgentRequestInfoResponse.from_strings([feedback])
        else:
            responses[request_id] = AgentRequestInfoResponse.approve()
    return responses or None


async def main() -> None:
    """Run the campaign workshop with a human review of the planner's brief."""
    client = get_chat_client()
    creative, critic, planner = create_campaign_team(client)

    workflow = (
        GroupChatBuilder(
            participants=[creative, critic, planner],
            orchestrator_agent=create_manager(client),
            max_rounds=10,
            intermediate_output_from=[creative, critic],
        )
        .with_request_info(agents=[planner])
        .build()
    )

    responses = await handle_events(workflow.run(CAMPAIGN_BRIEF, stream=True))
    while responses:
        responses = await handle_events(workflow.run(responses=responses, stream=True))


if __name__ == "__main__":
    asyncio.run(main())

"""Magentic orchestration with human plan review: approve the manager's plan before the team starts.

    task -> manager (facts + plan) -> [expansion lead] -> researcher | analyst -> ... -> recommendation

With `enable_plan_review=True` the workflow pauses after planning and emits a
`MagenticPlanReviewRequest`. The expansion lead approves the plan or sends feedback; with feedback,
the manager revises the plan and asks again. The same review happens if the manager replans later.

Run:
    uv run samples/05_magentic/plan_review.py
"""

import asyncio
from collections.abc import AsyncIterable

from agent_framework import AgentResponseUpdate, WorkflowEvent
from agent_framework.orchestrations import MagenticBuilder, MagenticPlanReviewRequest, MagenticPlanReviewResponse
from site_team import TASK, create_manager, create_site_team

from zava import delta_text, get_chat_client


async def handle_events(stream: AsyncIterable[WorkflowEvent]) -> dict[str, MagenticPlanReviewResponse] | None:
    """Stream the team's work and collect the expansion lead's decision on each proposed plan."""
    pending: dict[str, MagenticPlanReviewRequest] = {}
    last_author: str | None = None
    async for event in stream:
        if event.type == "request_info" and isinstance(event.data, MagenticPlanReviewRequest):
            pending[event.request_id] = event.data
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

    responses: dict[str, MagenticPlanReviewResponse] = {}
    for request_id, review in pending.items():
        print(f"\n--- Proposed plan ---\n{review.plan.text}\n")
        feedback = input("Expansion lead: press Enter to approve, or type feedback: ").strip()
        responses[request_id] = review.revise(feedback) if feedback else review.approve()
    return responses or None


async def main() -> None:
    """Run the site selection with a human review of the manager's plan."""
    client = get_chat_client()
    team = create_site_team(client)

    workflow = MagenticBuilder(
        participants=team,
        manager_agent=create_manager(client),
        intermediate_output_from=team,
        enable_plan_review=True,
        max_round_count=10,
        max_stall_count=3,
        max_reset_count=2,
    ).build()

    responses = await handle_events(workflow.run(TASK, stream=True))
    while responses:
        responses = await handle_events(workflow.run(responses=responses, stream=True))


if __name__ == "__main__":
    asyncio.run(main())

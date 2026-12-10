"""Concurrent orchestration with human-in-the-loop: review each assessment before the decision.

    product idea -> pricing        -> [reviewer]
                 -> sustainability -> [reviewer]   -> decision_lead -> recommendation
                 -> legal          -> [reviewer]

`.with_request_info()` without arguments pauses after every expert and emits one `request_info`
event per assessment. The reviewer approves it or sends guidance; with guidance, that expert revises
its assessment and the workflow pauses again. The aggregator only runs once all three are approved.

Run:
    uv run samples/02_concurrent/request_info.py
"""

import asyncio
from collections.abc import AsyncIterable

from agent_framework import AgentExecutorResponse, WorkflowEvent
from agent_framework.orchestrations import AgentRequestInfoResponse, ConcurrentBuilder
from experts import PRODUCT_IDEA, create_decision_lead, create_experts

from zava import get_chat_client


async def handle_events(stream: AsyncIterable[WorkflowEvent]) -> dict[str, AgentRequestInfoResponse] | None:
    """Print the recommendation and collect the reviewer's decision for each pending assessment."""
    pending: dict[str, AgentExecutorResponse] = {}
    async for event in stream:
        if event.type == "request_info" and isinstance(event.data, AgentExecutorResponse):
            pending[event.request_id] = event.data
        elif event.type == "output":
            print(f"\n[FINAL] decision_lead\n{event.data}")

    responses: dict[str, AgentRequestInfoResponse] = {}
    for request_id, assessment in pending.items():
        print(f"\n--- Assessment by {assessment.executor_id} ---\n{assessment.agent_response.text}\n")
        guidance = input("Reviewer: press Enter to approve, or type guidance: ").strip()
        if guidance:
            responses[request_id] = AgentRequestInfoResponse.from_strings([guidance])
        else:
            responses[request_id] = AgentRequestInfoResponse.approve()
    return responses or None


async def main() -> None:
    """Ask all experts in parallel with a human review of each assessment."""
    client = get_chat_client()
    decision_lead = create_decision_lead(client)

    async def recommend(results: list[AgentExecutorResponse]) -> str:
        assessments = "\n\n".join(f"## {r.executor_id}\n{r.agent_response.text}" for r in results)
        response = await decision_lead.run(f"{PRODUCT_IDEA}\n{assessments}")
        return response.text

    workflow = (
        ConcurrentBuilder(participants=create_experts(client)).with_aggregator(recommend).with_request_info().build()
    )

    responses = await handle_events(workflow.run(PRODUCT_IDEA, stream=True))
    while responses:
        responses = await handle_events(workflow.run(responses=responses, stream=True))


if __name__ == "__main__":
    asyncio.run(main())

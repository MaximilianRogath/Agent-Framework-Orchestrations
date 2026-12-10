"""Sequential orchestration with human-in-the-loop: marketing lead sign-off.

Same pipeline as basic.py, but the workflow pauses after the brand_reviewer:

    copywriter -> brand_reviewer -> [marketing lead] -> localizer

`.with_request_info(agents=["brand_reviewer"])` emits a `request_info` event carrying the reviewer's
response. The marketing lead either approves it (the pipeline continues to the localizer) or sends
feedback (the reviewer revises and the workflow pauses again).

Run:
    uv run samples/01_sequential/request_info.py
"""

import asyncio
from collections.abc import AsyncIterable

from agent_framework import Agent, AgentExecutorResponse, AgentResponseUpdate, WorkflowEvent
from agent_framework.orchestrations import AgentRequestInfoResponse, SequentialBuilder

from zava import delta_text, get_chat_client

PRODUCT_BRIEF = """\
Product: Zava ProDrill 20V
- Brushless cordless drill/driver, 20V, 65 Nm torque
- Two 2.0 Ah batteries, 45-minute fast charger
- 1.3 kg, LED work light, 13 mm metal chuck
- 5-year warranty when registered online
Target audience: ambitious DIYers renovating their home.
"""


async def handle_events(stream: AsyncIterable[WorkflowEvent]) -> dict[str, AgentRequestInfoResponse] | None:
    """Print the final output and collect the marketing lead's decision for each pending review."""
    pending: dict[str, AgentExecutorResponse] = {}
    async for event in stream:
        if event.type == "request_info" and isinstance(event.data, AgentExecutorResponse):
            pending[event.request_id] = event.data
        elif event.type == "output" and isinstance(event.data, AgentResponseUpdate):
            print(delta_text(event.data), end="", flush=True)

    responses: dict[str, AgentRequestInfoResponse] = {}
    for request_id, review in pending.items():
        print(f"\n--- Review by {review.executor_id} ---\n{review.agent_response.text}\n")
        feedback = input("Marketing lead: press Enter to approve, or type feedback: ").strip()
        if feedback:
            responses[request_id] = AgentRequestInfoResponse.from_strings([feedback])
        else:
            responses[request_id] = AgentRequestInfoResponse.approve()
            print("\n[FINAL] localizer\n")
    return responses or None


async def main() -> None:
    """Run the launch-copy pipeline with a human review before localization."""
    client = get_chat_client()

    copywriter = Agent(
        client=client,
        name="copywriter",
        instructions=(
            "You are Zava's senior copywriter. Write English web-shop copy for the product brief: "
            "a headline (max 8 words) and a description of 3-4 sentences. Use only facts from the brief."
        ),
    )

    brand_reviewer = Agent(
        client=client,
        name="brand_reviewer",
        instructions=(
            "You are Zava's brand reviewer. Zava's voice is practical, confident and friendly; "
            "no superlatives like 'best' or 'ultimate', no exclamation marks. "
            "Apply any feedback from the marketing lead. "
            "Return only the corrected headline and description, nothing else."
        ),
    )

    localizer = Agent(
        client=client,
        name="localizer",
        instructions=(
            "You are Zava's German localizer. Translate the copy into natural German for zava.de, "
            "addressing customers with 'du'. Keep units and product names unchanged. "
            "Return only the German headline and description."
        ),
    )

    workflow = (
        SequentialBuilder(
            participants=[copywriter, brand_reviewer, localizer],
            chain_only_agent_responses=True,
            ensure_trailing_user_turn=True,
        )
        .with_request_info(agents=["brand_reviewer"])
        .build()
    )

    responses = await handle_events(workflow.run(PRODUCT_BRIEF, stream=True))
    while responses:
        responses = await handle_events(workflow.run(responses=responses, stream=True))
    print()


if __name__ == "__main__":
    asyncio.run(main())

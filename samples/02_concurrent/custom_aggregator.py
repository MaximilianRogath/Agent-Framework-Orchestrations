"""Concurrent orchestration with a custom aggregator: one go/no-go recommendation.

    product idea -> pricing
                 -> sustainability   -> decision_lead -> recommendation
                 -> legal

`.with_aggregator(callback)` replaces the default aggregator. The callback receives one
AgentExecutorResponse per expert, and its return value becomes the workflow output. Here it hands
the three assessments to a decision_lead agent that writes the final recommendation.

Run:
    uv run samples/02_concurrent/custom_aggregator.py
"""

import asyncio

from agent_framework import AgentExecutorResponse
from agent_framework.orchestrations import ConcurrentBuilder
from experts import PRODUCT_IDEA, create_decision_lead, create_experts

from zava import get_chat_client


async def main() -> None:
    """Ask all experts in parallel and let the decision lead merge their views."""
    client = get_chat_client()
    decision_lead = create_decision_lead(client)

    async def recommend(results: list[AgentExecutorResponse]) -> str:
        assessments = "\n\n".join(f"## {r.executor_id}\n{r.agent_response.text}" for r in results)
        response = await decision_lead.run(f"{PRODUCT_IDEA}\n{assessments}")
        return response.text

    workflow = ConcurrentBuilder(participants=create_experts(client)).with_aggregator(recommend).build()

    result = await workflow.run(PRODUCT_IDEA)
    print(result.get_outputs()[0])


if __name__ == "__main__":
    asyncio.run(main())

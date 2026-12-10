"""Concurrent orchestration: three experts assess a product idea in parallel.

    product idea -> pricing
                 -> sustainability   -> default aggregator -> one AgentResponse
                 -> legal

The dispatcher fans the same prompt out to every participant. The default aggregator waits for all of
them and yields a single AgentResponse containing each expert's reply.

Run:
    uv run samples/02_concurrent/basic.py
"""

import asyncio

from agent_framework import AgentResponse
from agent_framework.orchestrations import ConcurrentBuilder
from experts import PRODUCT_IDEA, create_experts

from zava import get_chat_client


async def main() -> None:
    """Ask all experts in parallel and print their assessments."""
    client = get_chat_client()

    workflow = ConcurrentBuilder(participants=create_experts(client)).build()

    result = await workflow.run(PRODUCT_IDEA)

    for output in result.get_outputs():
        if isinstance(output, AgentResponse):
            for message in output.messages:
                print(f"\n[{message.author_name}]\n{message.text}")


if __name__ == "__main__":
    asyncio.run(main())

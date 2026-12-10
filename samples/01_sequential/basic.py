"""Sequential orchestration: Zava product launch copy.

A new Zava product needs launch copy for the German web shop. Three agents work as a pipeline:

    copywriter -> brand_reviewer -> localizer

`chain_only_agent_responses=True` makes each agent see only the previous agent's output, so every
step transforms the prior result instead of re-reading the whole conversation. Because that input is
a single assistant message, `ensure_trailing_user_turn=True` appends a "please continue." user turn
so the next model reliably treats it as work to do. The copywriter and brand_reviewer stream as
intermediate output; the localizer produces the final output.

Run:
    uv run samples/01_sequential/basic.py
"""

import asyncio

from agent_framework import Agent, AgentResponseUpdate
from agent_framework.orchestrations import SequentialBuilder

from zava import delta_text, get_chat_client

PRODUCT_BRIEF = """\
Product: Zava ProDrill 20V
- Brushless cordless drill/driver, 20V, 65 Nm torque
- Two 2.0 Ah batteries, 45-minute fast charger
- 1.3 kg, LED work light, 13 mm metal chuck
- 5-year warranty when registered online
Target audience: ambitious DIYers renovating their home.
"""


async def main() -> None:
    """Run the launch-copy pipeline and stream each step."""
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

    workflow = SequentialBuilder(
        participants=[copywriter, brand_reviewer, localizer],
        chain_only_agent_responses=True,
        ensure_trailing_user_turn=True,
        intermediate_output_from=[copywriter, brand_reviewer],
    ).build()

    last_author: str | None = None
    async for event in workflow.run(PRODUCT_BRIEF, stream=True):
        if event.type in ("intermediate", "output") and isinstance(event.data, AgentResponseUpdate):
            text = delta_text(event.data)
            if not text:
                continue
            if event.data.author_name != last_author:
                label = "FINAL" if event.type == "output" else "step"
                print(f"\n\n[{label}] {event.data.author_name}\n")
                last_author = event.data.author_name
            print(text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())

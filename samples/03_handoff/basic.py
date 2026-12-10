"""Handoff orchestration: a customer service chat routed between specialists.

    customer -> triage -> orders | returns | product_advice
                  ^__________________|  (any agent can hand off to any other)

HandoffBuilder gives every agent a `handoff_to_<name>` tool for each other participant. The active
agent either answers or calls a handoff tool, and the target agent takes over the conversation. When
an agent answers without handing off, the workflow emits a `HandoffAgentUserRequest` and waits for
the customer's next message.

Run (interactive, press Enter on an empty line to end the chat):
    uv run samples/03_handoff/basic.py

Try: "Where is my order ZV-1002?", then "The drill from ZV-1001 is broken, I want to return it."
"""

import asyncio

from agent_framework import AgentResponse, WorkflowEvent
from agent_framework.orchestrations import HandoffAgentUserRequest, HandoffBuilder
from support_team import create_support_team

from zava import get_chat_client


def handle_events(events: list[WorkflowEvent]) -> list[WorkflowEvent]:
    """Print handoffs and agent replies; return the pending requests for customer input."""
    requests: list[WorkflowEvent] = []
    for event in events:
        if event.type == "handoff_sent":
            print(f"[handoff] {event.data.source} -> {event.data.target}")
        elif event.type == "output" and isinstance(event.data, AgentResponse):
            for message in event.data.messages:
                if message.text:
                    print(f"{message.author_name}: {message.text}")
        elif event.type == "request_info" and isinstance(event.data, HandoffAgentUserRequest):
            requests.append(event)
    return requests


async def main() -> None:
    """Run the support chat, reading customer replies from the console."""
    triage, specialists = create_support_team(get_chat_client())

    workflow = HandoffBuilder(participants=[triage, *specialists]).with_start_agent(triage).build()

    requests = handle_events(await workflow.run(input("Customer: ")))
    while requests:
        text = input("\nCustomer: ").strip()
        reply = HandoffAgentUserRequest.create_response(text) if text else HandoffAgentUserRequest.terminate()
        requests = handle_events(await workflow.run(responses={r.request_id: reply for r in requests}))


if __name__ == "__main__":
    asyncio.run(main())

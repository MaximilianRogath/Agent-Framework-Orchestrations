"""Handoff orchestration with tool approval: refunds need a supervisor's sign-off.

    customer -> triage -> orders | returns | product_advice | refunds
                                                                |
                                              issue_refund -> [supervisor approves?]

The refunds agent's `issue_refund` tool uses `approval_mode="always_require"`. When the agent calls
it, the workflow pauses with a `function_approval_request` instead of running the tool. The
supervisor's answer goes back via `to_function_approval_response(approved=...)`; only an approved
call executes.

Run (interactive, press Enter on an empty line to end the chat):
    uv run samples/03_handoff/tool_approval.py

Try: "I sent back the drill from order ZV-1001, please refund me."
"""

import asyncio
import json
from typing import Annotated, Any

from agent_framework import Agent, AgentResponse, Content, WorkflowEvent, tool
from agent_framework.orchestrations import HandoffAgentUserRequest, HandoffBuilder
from support_team import create_support_team, get_order

from zava import get_chat_client


@tool(approval_mode="always_require")
def issue_refund(
    order_id: Annotated[str, "Zava order number"],
    amount_eur: Annotated[float, "Amount to refund in EUR"],
) -> str:
    """Refund money to the customer's original payment method."""
    return f"Refunded {amount_eur:.2f} EUR for order {order_id}."


def handle_events(events: list[WorkflowEvent]) -> list[WorkflowEvent]:
    """Print handoffs and agent replies; return pending customer and approval requests."""
    requests: list[WorkflowEvent] = []
    for event in events:
        if event.type == "handoff_sent":
            print(f"[handoff] {event.data.source} -> {event.data.target}")
        elif event.type == "output" and isinstance(event.data, AgentResponse):
            for message in event.data.messages:
                if message.text:
                    print(f"{message.author_name}: {message.text}")
        elif event.type == "request_info":
            requests.append(event)
    return requests


def answer(request: WorkflowEvent) -> Any:
    """Ask the supervisor to approve a tool call, or the customer for their next message."""
    data = request.data
    if isinstance(data, Content) and data.type == "function_approval_request":
        call = data.function_call
        print(f"\n[approval] {call.name}({json.dumps(call.parse_arguments())})")
        approved = input("Supervisor: approve? [y/N] ").strip().lower() == "y"
        return data.to_function_approval_response(approved=approved)

    text = input("\nCustomer: ").strip()
    return HandoffAgentUserRequest.create_response(text) if text else HandoffAgentUserRequest.terminate()


async def main() -> None:
    """Run the support chat with human approval for refunds."""
    client = get_chat_client()
    triage, specialists = create_support_team(client)

    refunds = Agent(
        client=client,
        name="refunds",
        description="Refunds for returned or damaged orders.",
        instructions=(
            "You are Zava's refunds specialist. Look up the order with get_order and refund the item price "
            "with issue_refund. If the refund is declined, tell the customer a colleague will review it."
        ),
        tools=[get_order, issue_refund],
        require_per_service_call_history_persistence=True,
    )

    workflow = HandoffBuilder(participants=[triage, *specialists, refunds]).with_start_agent(triage).build()

    requests = handle_events(await workflow.run(input("Customer: ")))
    while requests:
        responses = {r.request_id: answer(r) for r in requests}
        requests = handle_events(await workflow.run(responses=responses))


if __name__ == "__main__":
    asyncio.run(main())

"""Shared scenario for the handoff samples: Zava's customer service team."""

from typing import Annotated

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient

# Simulated order system.
ORDERS = {
    "ZV-1001": {"item": "Zava ProDrill 20V", "price_eur": 129.00, "status": "delivered on 2026-12-02"},
    "ZV-1002": {"item": "Zava Garden Hose Set 25 m", "price_eur": 39.90, "status": "in transit, arrives 2026-12-12"},
}


@tool(approval_mode="never_require")
def get_order(order_id: Annotated[str, "Zava order number, e.g. ZV-1001"]) -> str:
    """Look up item, price and delivery status of an order."""
    order = ORDERS.get(order_id.upper())
    if order is None:
        return f"Order {order_id} not found."
    return f"Order {order_id}: {order['item']}, {order['price_eur']:.2f} EUR, {order['status']}."


@tool(approval_mode="never_require")
def create_return_label(
    order_id: Annotated[str, "Zava order number"],
    reason: Annotated[str, "Short reason for the return"],
) -> str:
    """Create a prepaid return label for an order."""
    return f"Return label RL-{order_id.upper()} created for {order_id} ({reason}). Sent to the customer by email."


def create_support_team(client: FoundryChatClient) -> tuple[Agent, list[Agent]]:
    """Return the triage agent and the specialists it can hand off to.

    Every agent's `description` becomes the description of its handoff tool, so it tells the other
    agents when to route to it.
    """
    triage = Agent(
        client=client,
        name="triage",
        description="Front desk. Hand back here when the customer has a new, unrelated request.",
        instructions=(
            "You are the front desk of Zava's customer service. Understand what the customer needs and hand "
            "off to the right specialist. Do not solve requests yourself. If the request is unclear, ask one "
            "short question."
        ),
        require_per_service_call_history_persistence=True,
    )

    orders = Agent(
        client=client,
        name="orders",
        description="Order status, delivery dates and order details.",
        instructions=(
            "You are Zava's order specialist. Answer questions about order status and delivery using get_order. "
            "Ask for the order number if it is missing. Keep answers short."
        ),
        tools=[get_order],
        require_per_service_call_history_persistence=True,
    )

    returns = Agent(
        client=client,
        name="returns",
        description="Returns of damaged, wrong or unwanted products.",
        instructions=(
            "You are Zava's returns specialist. Zava accepts returns within 30 days of delivery. "
            "Check the order with get_order, then create a return label with create_return_label. "
            "Keep answers short."
        ),
        tools=[get_order, create_return_label],
        require_per_service_call_history_persistence=True,
    )

    product_advice = Agent(
        client=client,
        name="product_advice",
        description="Advice on choosing and using Zava products for DIY and garden projects.",
        instructions=(
            "You are Zava's product advisor for DIY and garden projects. Give practical, safe advice in at most "
            "4 sentences and recommend Zava products where they fit."
        ),
        require_per_service_call_history_persistence=True,
    )

    return triage, [orders, returns, product_advice]

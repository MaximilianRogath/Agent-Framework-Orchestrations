"""Shared scenario for the concurrent samples: three experts assess a new Zava product idea."""

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient

PRODUCT_IDEA = """\
Product idea: Zava MowPass
- Cordless 36V lawn mower offered as a monthly subscription instead of a purchase
- Includes mower, two batteries, blade service once a year and a swap after 3 years
- Planned price: 14.90 EUR per month, minimum term 12 months, cancel online
- Old batteries are collected by Zava and sent to recycling
Target market: homeowners in Germany with small to medium gardens.
"""


def create_experts(client: FoundryChatClient) -> list[Agent]:
    """Return the pricing, sustainability and legal experts that assess the idea in parallel."""
    pricing = Agent(
        client=client,
        name="pricing",
        instructions=(
            "You are Zava's pricing analyst. Assess the product idea from a pricing and margin perspective: "
            "is the price competitive against buying a mower, and is the model profitable? "
            "Answer in at most 4 bullet points and end with a one-line verdict."
        ),
    )

    sustainability = Agent(
        client=client,
        name="sustainability",
        instructions=(
            "You are Zava's sustainability lead. Assess the product idea for environmental impact: "
            "battery lifecycle, repair, reuse and logistics. "
            "Answer in at most 4 bullet points and end with a one-line verdict."
        ),
    )

    legal = Agent(
        client=client,
        name="legal",
        instructions=(
            "You are Zava's legal counsel for Germany. Assess the product idea for legal risks: "
            "subscription and consumer law, liability, battery regulation. Do not give definitive legal advice. "
            "Answer in at most 4 bullet points and end with a one-line verdict."
        ),
    )

    return [pricing, sustainability, legal]


def create_decision_lead(client: FoundryChatClient) -> Agent:
    """Return the agent that turns the expert assessments into a single recommendation."""
    return Agent(
        client=client,
        name="decision_lead",
        instructions=(
            "You are Zava's head of product. You receive assessments from pricing, sustainability and legal. "
            "Weigh them and reply with 'Recommendation: GO', 'GO WITH CONDITIONS' or 'NO GO', "
            "followed by at most 3 bullet points with the decisive reasons or conditions."
        ),
    )

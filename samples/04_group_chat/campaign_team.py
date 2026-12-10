"""Shared scenario for the group chat samples: Zava's spring campaign workshop."""

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient

CAMPAIGN_BRIEF = """\
Plan Zava's spring campaign "Garden Start".
- Goal: win first-time gardeners (25-40, renting or just bought a house)
- Timing: March to April, Germany
- Budget: 50,000 EUR
- Channels: social media and Zava stores
"""


def create_campaign_team(client: FoundryChatClient) -> list[Agent]:
    """Return the creative, critic and planner who discuss the campaign in one shared conversation."""
    creative = Agent(
        client=client,
        name="creative",
        description="Proposes and refines the campaign idea.",
        instructions=(
            "You are Zava's creative director. Propose one campaign idea: a name, the core idea in one sentence "
            "and two concrete activations. When the critic gives feedback, refine your idea instead of starting "
            "over. Keep it under 120 words."
        ),
    )

    critic = Agent(
        client=client,
        name="critic",
        description="Challenges the latest idea on budget, feasibility and brand fit.",
        instructions=(
            "You are Zava's head of marketing. Challenge the creative's latest idea on budget, feasibility and fit "
            "with Zava's practical, friendly brand. Name at most two concrete improvements. If the idea is ready, "
            "say 'Approved.' and why. Keep it under 80 words."
        ),
    )

    planner = Agent(
        client=client,
        name="planner",
        description="Turns the approved idea into a short campaign brief.",
        instructions=(
            "You are Zava's campaign planner. Turn the latest approved idea into a brief: name, core idea, "
            "activations, budget split across the 50,000 EUR and two KPIs. Use a short bullet list."
        ),
    )

    return [creative, critic, planner]


def create_manager(client: FoundryChatClient) -> Agent:
    """Return the manager that picks the next speaker and decides when the workshop ends."""
    return Agent(
        client=client,
        name="manager",
        instructions=(
            "You moderate Zava's campaign workshop. Start with the creative. Alternate creative and critic "
            "until the critic approves, at most two feedback rounds. Then let the planner write the brief "
            "and end the workshop."
        ),
    )

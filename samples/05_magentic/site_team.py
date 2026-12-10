"""Shared scenario for the Magentic samples: choosing the site for Zava's next store."""

import json

from agent_framework import Agent, tool
from agent_framework.foundry import FoundryChatClient

TASK = """\
Zava wants to open its next store in the Munich area and has three candidate sites.
Compare them, estimate first-year revenue, operating profit and the payback period of the opening
investment for each, and recommend one site with a short rationale and the main risk.
Base everything on the site survey and Zava's store benchmarks. Operating profit is gross profit minus
rent and staff cost; other costs and the ramp-up phase are out of scope for this first screening.
"""

# Simulated site survey from Zava's real estate team.
CANDIDATE_SITES = [
    {
        "site": "Garching Nord",
        "catchment_households": 38_000,
        "share_homeowners": 0.58,
        "monthly_rent_eur": 41_000,
        "opening_investment_eur": 2_400_000,
        "nearby_competitors": 1,
        "note": "New residential district, motorway exit 2 minutes away.",
    },
    {
        "site": "Pasing Arcaden",
        "catchment_households": 72_000,
        "share_homeowners": 0.31,
        "monthly_rent_eur": 68_000,
        "opening_investment_eur": 3_100_000,
        "nearby_competitors": 3,
        "note": "Inner-city mall, strong footfall, limited parking.",
    },
    {
        "site": "Unterhaching Gewerbepark",
        "catchment_households": 29_000,
        "share_homeowners": 0.66,
        "monthly_rent_eur": 27_000,
        "opening_investment_eur": 1_900_000,
        "nearby_competitors": 0,
        "note": "Retail park next to a garden centre, large car park.",
    },
]

# Zava benchmarks from existing stores.
BENCHMARKS = {
    "share_of_households_becoming_customers": "0.20, minus 0.04 per nearby competitor",
    "yearly_spend_per_customer_household_eur": {"homeowner": 1200, "renter": 350},
    "gross_margin": 0.35,
    "yearly_staff_cost_per_store_eur": 600_000,
}


@tool(approval_mode="never_require")
def get_candidate_sites() -> str:
    """Return the real estate team's survey of all candidate sites as JSON."""
    return json.dumps(CANDIDATE_SITES)


@tool(approval_mode="never_require")
def get_benchmarks() -> str:
    """Return Zava's store benchmarks (customer share, spend per household, margin, staff cost) as JSON."""
    return json.dumps(BENCHMARKS)


def create_site_team(client: FoundryChatClient) -> list[Agent]:
    """Return the researcher, who gathers the facts, and the analyst, who runs the numbers."""
    researcher = Agent(
        client=client,
        name="researcher",
        description="Retrieves the candidate site survey and Zava's store benchmarks.",
        instructions=(
            "You are Zava's market researcher. Use your tools to retrieve the facts that were asked for and "
            "report them without calculating anything yourself."
        ),
        tools=[get_candidate_sites, get_benchmarks],
    )

    analyst = Agent(
        client=client,
        name="analyst",
        description="Calculates revenue, profit and payback figures with Python code.",
        instructions=(
            "You are Zava's financial analyst. Calculate with code, never in your head. Show each result in a "
            "small table and state your assumptions."
        ),
        tools=client.get_code_interpreter_tool(),
    )

    return [researcher, analyst]


def create_manager(client: FoundryChatClient) -> Agent:
    """Return the agent that plans the work, tracks progress and writes the final recommendation."""
    return Agent(
        client=client,
        name="manager",
        description="Leads Zava's site selection.",
        instructions="You lead Zava's site selection. Delegate fact finding and calculations to your team.",
    )

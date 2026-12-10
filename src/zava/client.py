"""Foundry chat client factory."""

import os

from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv


def get_chat_client() -> FoundryChatClient:
    """Create the Foundry chat client shared by all samples.

    Reads FOUNDRY_PROJECT_ENDPOINT and FOUNDRY_MODEL from the environment (or a .env file)
    and authenticates with the Azure CLI (`az login`).
    """
    load_dotenv()
    return FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["FOUNDRY_MODEL"],
        credential=AzureCliCredential(),
    )

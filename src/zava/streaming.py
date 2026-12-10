"""Helpers for printing streamed agent output."""

from agent_framework import AgentResponseUpdate


def delta_text(update: AgentResponseUpdate) -> str:
    """Return only the text a streaming update appends.

    Providers such as the Responses API finish a text part with a `merge_mode="replace"` update that
    repeats the full text. Skipping those avoids printing every answer twice.
    """
    return "".join(c.text or "" for c in update.contents if c.type == "text" and c.merge_mode != "replace")

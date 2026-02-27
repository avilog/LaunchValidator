"""Abstract base class for LLM providers."""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Interface that all LLM providers must implement."""

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Send a prompt to the LLM and return the text response.

        Args:
            system_prompt: System-level instructions for the model.
            user_prompt: The user message / task description.

        Returns:
            The model's text response.
        """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name."""

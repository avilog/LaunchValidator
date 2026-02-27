"""LLM configuration for LaunchValidator."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class LLMProviderType(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"


# Default models per provider
DEFAULT_MODELS: dict[LLMProviderType, str] = {
    LLMProviderType.OPENAI: "gpt-4o",
    LLMProviderType.ANTHROPIC: "claude-sonnet-4-20250514",
    LLMProviderType.GOOGLE: "gemini-2.0-flash",
}

# Environment variable names for API keys
API_KEY_ENV_VARS: dict[LLMProviderType, str] = {
    LLMProviderType.OPENAI: "OPENAI_API_KEY",
    LLMProviderType.ANTHROPIC: "ANTHROPIC_API_KEY",
    LLMProviderType.GOOGLE: "GOOGLE_API_KEY",
}


@dataclass
class LLMConfig:
    """Configuration for the LLM provider."""
    provider: LLMProviderType = LLMProviderType.OPENAI
    api_key: str = ""
    model: str = ""  # empty = use default for provider

    @property
    def effective_model(self) -> str:
        return self.model or DEFAULT_MODELS[self.provider]

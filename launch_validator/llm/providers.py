"""Concrete LLM provider implementations."""

from __future__ import annotations

from launch_validator.llm.base import LLMProvider
from launch_validator.llm.config import LLMConfig, LLMProviderType


class OpenAIProvider(LLMProvider):
    """OpenAI (GPT) provider."""

    def __init__(self, config: LLMConfig) -> None:
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "OpenAI provider requires the 'openai' package. "
                "Install it with: pip install launch-validator[openai]"
            )
        self._client = OpenAI(api_key=config.api_key)
        self._model = config.effective_model

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=8000,
        )
        return response.choices[0].message.content or ""

    @property
    def name(self) -> str:
        return f"OpenAI ({self._model})"


class AnthropicProvider(LLMProvider):
    """Anthropic (Claude) provider."""

    def __init__(self, config: LLMConfig) -> None:
        try:
            import anthropic
        except ImportError:
            raise ImportError(
                "Anthropic provider requires the 'anthropic' package. "
                "Install it with: pip install launch-validator[anthropic]"
            )
        self._client = anthropic.Anthropic(api_key=config.api_key)
        self._model = config.effective_model

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=8000,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt},
            ],
        )
        return message.content[0].text

    @property
    def name(self) -> str:
        return f"Anthropic ({self._model})"


class GoogleProvider(LLMProvider):
    """Google (Gemini) provider."""

    def __init__(self, config: LLMConfig) -> None:
        try:
            from google import genai
        except ImportError:
            raise ImportError(
                "Google provider requires the 'google-genai' package. "
                "Install it with: pip install launch-validator[google]"
            )
        self._client = genai.Client(api_key=config.api_key)
        self._model = config.effective_model

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        from google.genai import types

        response = self._client.models.generate_content(
            model=self._model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.7,
                max_output_tokens=8000,
            ),
        )
        return response.text or ""

    @property
    def name(self) -> str:
        return f"Google ({self._model})"


_PROVIDER_MAP: dict[LLMProviderType, type[LLMProvider]] = {
    LLMProviderType.OPENAI: OpenAIProvider,
    LLMProviderType.ANTHROPIC: AnthropicProvider,
    LLMProviderType.GOOGLE: GoogleProvider,
}


def create_provider(config: LLMConfig) -> LLMProvider:
    """Factory: create an LLM provider from config."""
    cls = _PROVIDER_MAP[config.provider]
    return cls(config)

"""LLM response cache using LangChain's SQLite cache backend."""

from __future__ import annotations

import os

from launch_validator.llm.base import LLMProvider
from launch_validator.llm.config import DEFAULT_CACHE_DIR, DEFAULT_CACHE_DB


def _get_cache():
    """Lazily create and return a LangChain SQLiteCache instance."""
    try:
        from langchain_community.cache import SQLiteCache
    except ImportError:
        raise ImportError(
            "Caching requires the 'langchain-community' package. "
            "Install it with: pip install launch-validator[cache]"
        )
    os.makedirs(DEFAULT_CACHE_DIR, exist_ok=True)
    return SQLiteCache(database_path=DEFAULT_CACHE_DB)


class CachedProvider(LLMProvider):
    """Wraps any LLMProvider with a LangChain SQLite cache.

    On each call to ``complete()``, the cache is checked first. If a hit
    is found the cached response is returned immediately, saving both
    time and API cost.  On a miss, the underlying provider is called and
    the result is stored for future use.
    """

    def __init__(self, provider: LLMProvider) -> None:
        self._provider = provider
        self._cache = _get_cache()

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        from langchain_core.outputs import Generation

        # Build cache keys
        prompt = f"{system_prompt}\n---\n{user_prompt}"
        llm_string = self._provider.name

        # Cache lookup
        results = self._cache.lookup(prompt, llm_string)
        if results:
            return results[0].text

        # Cache miss — call the real provider
        response = self._provider.complete(system_prompt, user_prompt)

        # Store in cache
        self._cache.update(prompt, llm_string, [Generation(text=response)])

        return response

    @property
    def name(self) -> str:
        return f"{self._provider.name} (cached)"

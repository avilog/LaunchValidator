"""Web scraping using Playwright (auth) + Crawl4AI (extraction).

Architecture:
  - Playwright manages authenticated browser state (one-time manual login, then reuse).
  - Crawl4AI renders JS-heavy pages and extracts data via CSS schemas + markdown.
  - LLM extraction turns markdown into structured dataclasses.
"""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

from launch_validator.llm.base import LLMProvider
from launch_validator.models import CofounderProfile, ExperienceLevel, StartupIdea, UserProfile


# ── Constants ──────────────────────────────────────────────────────────────────

BROWSER_PROFILE_DIR = Path(".cache/browser_profile")

# CSS extraction schema for LinkedIn profile pages.
# LinkedIn's class names change, so this is a best-effort fast path;
# LLM extraction from the full markdown is always used as the reliable source.
LINKEDIN_PROFILE_SCHEMA = {
    "name": "LinkedInProfile",
    "baseSelector": "main",
    "fields": [
        {"name": "full_name", "selector": "h1", "type": "text", "default": ""},
        {"name": "headline", "selector": "div.text-body-medium", "type": "text", "default": ""},
    ],
}


# ── Async helpers ──────────────────────────────────────────────────────────────

def _run(coro):
    """Run an async coroutine from synchronous code."""
    return asyncio.run(coro)


# ── Playwright Auth ────────────────────────────────────────────────────────────

async def _setup_browser_auth(profile_dir: Path, login_url: str) -> None:
    """Open a *visible* Playwright browser for manual login, then persist state."""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        raise ImportError(
            "Playwright is required for authenticated scraping. "
            "Install with: pip install crawl4ai && crawl4ai-setup"
        )

    profile_dir.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto(login_url)

        # Wait until the user reaches the feed (login complete) — 5 min timeout.
        try:
            await page.wait_for_url("**/feed**", timeout=300_000)
        except Exception:
            pass  # User may navigate elsewhere; cookies are still saved.

        await context.close()


def ensure_linkedin_auth() -> Path:
    """Ensure we have an authenticated browser profile for LinkedIn.

    On first run, opens a visible Chromium window so the user can log in.
    Returns the profile directory path (reusable for subsequent scrapes).
    """
    profile_dir = BROWSER_PROFILE_DIR / "linkedin"
    has_data = profile_dir.exists() and any(profile_dir.iterdir())

    if not has_data:
        print("\n  First-time LinkedIn setup — a browser window will open.")
        print("  Please log in to LinkedIn, then wait for the feed to load.\n")
        _run(_setup_browser_auth(profile_dir, "https://www.linkedin.com/login"))
        print("  Browser state saved. Future LinkedIn scrapes will reuse this session.\n")

    return profile_dir


# ── Crawl4AI Page Fetching ─────────────────────────────────────────────────────

async def _crawl_authenticated(
    url: str,
    profile_dir: Path,
    css_schema: dict | None = None,
) -> tuple[str, list[dict] | None]:
    """Crawl an authenticated page with Crawl4AI (Playwright-backed).

    Returns ``(markdown, css_extracted_data_or_None)``.
    """
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

    browser_config = BrowserConfig(
        headless=True,
        use_persistent_context=True,
        user_data_dir=str(profile_dir),
    )

    run_kwargs: dict = {
        "cache_mode": CacheMode.BYPASS,
        "wait_for": "css:h1",
        "page_timeout": 30_000,
    }
    if css_schema:
        from crawl4ai import JsonCssExtractionStrategy

        run_kwargs["extraction_strategy"] = JsonCssExtractionStrategy(css_schema)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=CrawlerRunConfig(**run_kwargs))

    if not result.success:
        raise RuntimeError(f"Crawl failed: {result.error_message}")

    css_data = None
    if css_schema and result.extracted_content:
        try:
            css_data = json.loads(result.extracted_content)
        except (json.JSONDecodeError, TypeError):
            pass

    return result.markdown or "", css_data


async def _crawl_public(url: str) -> str:
    """Crawl a public page (no auth), return markdown."""
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

    browser_config = BrowserConfig(headless=True)
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        page_timeout=20_000,
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=run_config)

    if not result.success:
        raise RuntimeError(f"Crawl failed: {result.error_message}")

    return result.markdown or ""


# ── Public fetch API ───────────────────────────────────────────────────────────

def fetch_page(url: str) -> str:
    """Fetch a URL via Crawl4AI and return its markdown content.

    LinkedIn URLs automatically use the authenticated browser profile.
    Other URLs use a plain headless browser.

    Requires ``crawl4ai``.
    """
    try:
        import crawl4ai  # noqa: F401
    except ImportError:
        raise ImportError(
            "Web scraping requires the 'crawl4ai' package. "
            "Install with: pip install launch-validator[scrape]"
        )

    is_linkedin = "linkedin.com" in url.lower()

    if is_linkedin:
        profile_dir = ensure_linkedin_auth()
        markdown, _ = _run(_crawl_authenticated(url, profile_dir))
    else:
        markdown = _run(_crawl_public(url))

    # Truncate for LLM context limits.
    if len(markdown) > 12_000:
        markdown = markdown[:12_000] + "\n\n[... page truncated ...]"

    return markdown


def fetch_linkedin_profile(url: str) -> tuple[str, dict | None]:
    """Fetch a LinkedIn profile with CSS schema extraction + markdown.

    Returns ``(markdown_text, css_profile_dict_or_None)``.
    The CSS dict (when available) has keys ``full_name`` and ``headline``.
    """
    try:
        import crawl4ai  # noqa: F401
    except ImportError:
        raise ImportError(
            "Web scraping requires the 'crawl4ai' package. "
            "Install with: pip install launch-validator[scrape]"
        )

    profile_dir = ensure_linkedin_auth()
    markdown, css_data = _run(
        _crawl_authenticated(url, profile_dir, LINKEDIN_PROFILE_SCHEMA)
    )

    if len(markdown) > 12_000:
        markdown = markdown[:12_000] + "\n\n[... page truncated ...]"

    # css_data is a list (one entry per baseSelector match); flatten to first entry.
    css_profile = None
    if css_data and isinstance(css_data, list) and css_data:
        css_profile = css_data[0]
    elif css_data and isinstance(css_data, dict):
        css_profile = css_data

    return markdown, css_profile


# ── LLM Extraction Prompts ──────────────────────────────────────────────────

_LINKEDIN_EXTRACTION_PROMPT = """\
You are a data extraction assistant. Given the text content scraped from a \
LinkedIn profile page, extract structured information about the person.

Respond with ONLY valid JSON (no markdown fences). The JSON must have these fields:

{
  "name": "<full name>",
  "technical_skills": "<none|beginner|intermediate|advanced|expert>",
  "business_skills": "<none|beginner|intermediate|advanced|expert>",
  "domain_experience": "<industries/domains they have experience in>",
  "years_of_experience": <int, estimated from career history>,
  "has_cofounders": false,
  "cofounder_skills": "",
  "ambitions": "<inferred from headline/about/activity, or empty>",
  "network_strength": "<inferred from connections count, endorsements, activity>"
}

RULES:
- Infer technical_skills from job titles, skills section, and endorsements. \
  Engineer/Developer/CTO = advanced or expert. Product/Design = intermediate. \
  Non-tech roles = none or beginner.
- Infer business_skills from titles like CEO, Founder, VP Sales, MBA, etc.
- Estimate years_of_experience from the earliest job date to now.
- For domain_experience, list the industries they've worked in.
- Be conservative in estimates — don't over-inflate.
- If a field cannot be determined, use a sensible default.
"""

_WEBSITE_EXTRACTION_PROMPT = """\
You are a data extraction assistant. Given the text content scraped from a \
startup's website (landing page, about page, or homepage), extract structured \
information about the startup idea.

Respond with ONLY valid JSON (no markdown fences). The JSON must have these fields:

{
  "name": "<company/product name>",
  "one_liner": "<one-sentence value proposition or tagline>",
  "problem": "<the problem being solved, inferred from the copy>",
  "target_customer": "<who the product is for>",
  "solution": "<what the product does / how it solves the problem>",
  "revenue_model": "<pricing model if visible, or empty>",
  "unique_value_proposition": "<key differentiator or USP>",
  "existing_alternatives": "<competitors mentioned or implied, or empty>",
  "stage": "<idea|mvp|launched — infer from presence of pricing, signup, customers>"
}

RULES:
- Extract from what's actually on the page — don't invent details.
- If the page has pricing, a sign-up flow, or customer logos, the stage is "launched".
- If it mentions beta/waitlist, the stage is "mvp".
- If it's just a landing page with no product, the stage is "idea".
- For fields that can't be determined from the page, use an empty string.
- Keep descriptions concise (1-3 sentences each).
"""

_COFOUNDER_EXTRACTION_PROMPT = """\
You are a data extraction assistant. Given the text content scraped from a \
LinkedIn profile page, extract structured information about this person who \
is a co-founder of a startup.

Respond with ONLY valid JSON (no markdown fences). The JSON must have these fields:

{
  "name": "<full name>",
  "technical_skills": "<none|beginner|intermediate|advanced|expert>",
  "business_skills": "<none|beginner|intermediate|advanced|expert>",
  "domain_experience": "<industries/domains they have experience in>",
  "years_of_experience": <int, estimated from career history>,
  "role": "<current/likely role, e.g. CTO, COO, CPO — infer from headline/title>"
}

RULES:
- Infer technical_skills from job titles, skills section, endorsements.
- Infer business_skills from titles like CEO, Founder, VP Sales, MBA, etc.
- Estimate years_of_experience from the earliest job date to now.
- For role, use their most recent title or infer from their background.
- Be conservative — don't over-inflate.
"""


def _extract_json_from_response(text: str) -> dict:
    """Parse JSON from an LLM response, tolerating markdown fences."""
    text = text.strip()
    if text.startswith("{"):
        return json.loads(text)
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1).strip())
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError("Could not extract valid JSON from LLM response")


# ── LinkedIn → UserProfile ──────────────────────────────────────────────────

_EXP_MAP = {
    "none": ExperienceLevel.NONE,
    "beginner": ExperienceLevel.BEGINNER,
    "intermediate": ExperienceLevel.INTERMEDIATE,
    "advanced": ExperienceLevel.ADVANCED,
    "expert": ExperienceLevel.EXPERT,
}


def extract_profile_from_linkedin(
    page_text: str,
    provider: LLMProvider,
    css_data: dict | None = None,
) -> UserProfile:
    """Extract a ``UserProfile`` from LinkedIn content.

    *css_data* (from ``fetch_linkedin_profile``) pre-fills name/headline when the
    CSS schema matched. The LLM fills all remaining fields from *page_text*.
    """
    user_msg = (
        "Here is the scraped LinkedIn profile page content:\n\n"
        f"{page_text}\n\n"
        "Extract the person's profile as JSON."
    )
    raw = provider.complete(_LINKEDIN_EXTRACTION_PROMPT, user_msg)
    data = _extract_json_from_response(raw)

    profile = UserProfile()

    # Prefer CSS-extracted name (deterministic) if available, else LLM.
    if css_data and css_data.get("full_name", "").strip():
        profile.name = css_data["full_name"].strip()
    else:
        profile.name = data.get("name", "")

    profile.technical_skills = _EXP_MAP.get(
        data.get("technical_skills", "none"), ExperienceLevel.NONE
    )
    profile.business_skills = _EXP_MAP.get(
        data.get("business_skills", "none"), ExperienceLevel.NONE
    )
    profile.domain_experience = data.get("domain_experience", "")
    profile.years_of_experience = int(data.get("years_of_experience", 0))
    profile.has_cofounders = bool(data.get("has_cofounders", False))
    profile.cofounder_skills = data.get("cofounder_skills", "")
    profile.ambitions = data.get("ambitions", "")
    profile.network_strength = data.get("network_strength", "")

    return profile


# ── LinkedIn → CofounderProfile ──────────────────────────────────────────────

def extract_cofounder_from_linkedin(
    page_text: str,
    provider: LLMProvider,
    linkedin_url: str = "",
    css_data: dict | None = None,
) -> CofounderProfile:
    """Extract a ``CofounderProfile`` from LinkedIn page text."""
    user_msg = (
        "Here is the scraped LinkedIn profile page content:\n\n"
        f"{page_text}\n\n"
        "Extract the co-founder's profile as JSON."
    )
    raw = provider.complete(_COFOUNDER_EXTRACTION_PROMPT, user_msg)
    data = _extract_json_from_response(raw)

    name = data.get("name", "")
    if css_data and css_data.get("full_name", "").strip():
        name = css_data["full_name"].strip()

    return CofounderProfile(
        name=name,
        technical_skills=_EXP_MAP.get(
            data.get("technical_skills", "none"), ExperienceLevel.NONE
        ),
        business_skills=_EXP_MAP.get(
            data.get("business_skills", "none"), ExperienceLevel.NONE
        ),
        domain_experience=data.get("domain_experience", ""),
        years_of_experience=int(data.get("years_of_experience", 0)),
        role=data.get("role", ""),
        linkedin_url=linkedin_url,
    )


# ── Website → StartupIdea ───────────────────────────────────────────────────

def extract_idea_from_website(
    page_text: str,
    provider: LLMProvider,
) -> StartupIdea:
    """Extract a ``StartupIdea`` from a startup's website text."""
    user_msg = (
        "Here is the scraped startup website content:\n\n"
        f"{page_text}\n\n"
        "Extract the startup idea as JSON."
    )
    raw = provider.complete(_WEBSITE_EXTRACTION_PROMPT, user_msg)
    data = _extract_json_from_response(raw)

    idea = StartupIdea()
    idea.name = data.get("name", "")
    idea.one_liner = data.get("one_liner", "")
    idea.problem = data.get("problem", "")
    idea.target_customer = data.get("target_customer", "")
    idea.solution = data.get("solution", "")
    idea.revenue_model = data.get("revenue_model", "")
    idea.unique_value_proposition = data.get("unique_value_proposition", "")
    idea.existing_alternatives = data.get("existing_alternatives", "")
    idea.stage = data.get("stage", "idea")

    return idea

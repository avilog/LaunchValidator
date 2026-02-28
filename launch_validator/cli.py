"""Interactive CLI for LaunchValidator — collects idea + profile, runs validation, shows report."""

from __future__ import annotations

import os
import sys

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, Confirm
from rich.text import Text

from launch_validator.engine import validate
from launch_validator.llm.config import LLMConfig, LLMProviderType, API_KEY_ENV_VARS
from launch_validator.models import (
    CofounderProfile,
    ExperienceLevel,
    RiskTolerance,
    StartupIdea,
    TimeCommitment,
    UserProfile,
)
from launch_validator.report import print_report, save_report


console = Console()


# ── Input Helpers ────────────────────────────────────────────────────────────

def _choose(prompt_text: str, choices: dict[str, str], default: str | None = None) -> str:
    """Show numbered choices and return the selected key."""
    console.print(f"\n  [bold]{prompt_text}[/bold]")
    keys = list(choices.keys())
    for i, (key, desc) in enumerate(choices.items(), 1):
        marker = " [dim](default)[/dim]" if key == default else ""
        console.print(f"    [bold cyan]{i}[/bold cyan]. {desc}{marker}")

    while True:
        raw = Prompt.ask("  Choice", default=str(keys.index(default) + 1) if default else None, console=console)
        try:
            idx = int(raw) - 1
            if 0 <= idx < len(keys):
                return keys[idx]
        except ValueError:
            # Maybe they typed the key directly
            if raw in keys:
                return raw
        console.print(f"  [red]Please enter a number 1-{len(keys)}[/red]")


def _ask(prompt_text: str, default: str = "", required: bool = False) -> str:
    """Ask for free-text input."""
    suffix = " [dim](required)[/dim]" if required else ""
    while True:
        val = Prompt.ask(f"  {prompt_text}{suffix}", default=default, console=console)
        if required and not val.strip():
            console.print("  [red]This field is required.[/red]")
            continue
        return val.strip()


def _ask_float(prompt_text: str, default: float = 0.0) -> float:
    """Ask for a numeric value."""
    while True:
        raw = Prompt.ask(f"  {prompt_text}", default=str(default), console=console)
        try:
            return float(raw.replace(",", "").replace("$", ""))
        except ValueError:
            console.print("  [red]Please enter a number.[/red]")


# ── Sections ─────────────────────────────────────────────────────────────────

def _scrape_linkedin(provider, url: str) -> tuple[str, dict | None] | None:
    """Fetch a LinkedIn page, returning (markdown, css_data) or None on failure."""
    try:
        from launch_validator.scraper import fetch_linkedin_profile
        markdown, css_data = fetch_linkedin_profile(url)
        return markdown, css_data
    except ImportError as e:
        console.print(f"  [red]Error:[/red] {e}")
        return None
    except Exception as e:
        console.print(f"  [yellow]Could not fetch LinkedIn page:[/yellow] {e}")
        console.print("  [dim]You can still enter the information manually below.[/dim]")
        return None


def collect_profile(provider=None) -> UserProfile:
    """Interactive profile collection, with optional LinkedIn import."""
    console.print(Panel(
        "[bold]STEP 1: YOUR PROFILE[/bold]\n"
        "We need to understand YOU to assess founder-idea fit.\n"
        "Your skills, experience, and resources shape what you can realistically execute.",
        border_style="blue",
        padding=(1, 2),
    ))

    profile = UserProfile()

    # Offer LinkedIn import if LLM provider is available
    if provider is not None:
        use_linkedin = Confirm.ask(
            "  Import your profile from LinkedIn?",
            default=False,
            console=console,
        )
        if use_linkedin:
            url = _ask("Your LinkedIn profile URL (e.g. https://linkedin.com/in/yourname)", required=True)
            result = _scrape_linkedin(provider, url)
            if result is not None:
                page_text, css_data = result
                with console.status("[bold cyan]Extracting profile from LinkedIn...[/bold cyan]", spinner="dots"):
                    try:
                        from launch_validator.scraper import extract_profile_from_linkedin
                        profile = extract_profile_from_linkedin(page_text, provider, css_data=css_data)
                        console.print(f"  [green]Imported profile for: {profile.name}[/green]")
                        console.print("  [dim]Review and adjust the pre-filled values below.[/dim]\n")
                    except Exception as e:
                        console.print(f"  [yellow]Extraction failed:[/yellow] {e}")
                        console.print("  [dim]Entering manually instead.[/dim]\n")

    profile.name = _ask("Your name", default=profile.name or "")

    profile.technical_skills = ExperienceLevel(_choose(
        "Technical skills (coding, architecture, devops):",
        {"none": "None — I can't code", "beginner": "Beginner — basic scripting or no-code tools",
         "intermediate": "Intermediate — can build simple apps", "advanced": "Advanced — full-stack developer",
         "expert": "Expert — senior engineer / CTO level"},
        default=profile.technical_skills.value,
    ))

    profile.business_skills = ExperienceLevel(_choose(
        "Business skills (sales, marketing, strategy, finance):",
        {"none": "None — no business experience", "beginner": "Beginner — read some books/courses",
         "intermediate": "Intermediate — managed projects or small teams",
         "advanced": "Advanced — led business functions / founded before",
         "expert": "Expert — serial entrepreneur / executive"},
        default=profile.business_skills.value,
    ))

    profile.domain_experience = _ask(
        "What industry/domain do you know best?",
        default=profile.domain_experience,
    )
    profile.years_of_experience = IntPrompt.ask(
        "  Years of professional experience",
        default=profile.years_of_experience,
        console=console,
    )

    profile.ambitions = _ask(
        "What's your big ambition? (e.g., 'build a $1M ARR business', 'quit my job', 'change healthcare')",
        default=profile.ambitions,
    )

    profile.available_budget = _ask_float("Available budget for this idea (USD)", default=profile.available_budget)
    profile.runway_months = IntPrompt.ask(
        "  How many months can you sustain yourself without income from this?",
        default=profile.runway_months,
        console=console,
    )

    profile.time_commitment = TimeCommitment(_choose(
        "Time you can commit:",
        {"side_project": "Side project (<10 hrs/week)", "part_time": "Part-time (10-30 hrs/week)",
         "full_time": "Full-time (30-50 hrs/week)", "all_in": "All-in (50+ hrs/week)"},
        default=profile.time_commitment.value,
    ))

    profile.risk_tolerance = RiskTolerance(_choose(
        "Risk tolerance:",
        {"low": "Low — I need stability and safety",
         "medium": "Medium — willing to take calculated risks",
         "high": "High — comfortable with big bets and uncertainty"},
        default=profile.risk_tolerance.value,
    ))

    profile.network_strength = _ask(
        "Describe your professional network (e.g., 'strong in fintech', 'mostly developers', 'limited')",
        default=profile.network_strength,
    )

    # ── Co-founders ──
    profile.has_cofounders = Confirm.ask("  Do you have co-founders?", default=False, console=console)
    if profile.has_cofounders:
        profile.cofounder_skills = _ask("Summarize your co-founders' key skills (e.g., 'technical, backend, ML')")
        _collect_cofounders(profile, provider)

    return profile


def _collect_cofounders(profile: UserProfile, provider=None) -> None:
    """Collect detailed co-founder profiles (manually or via LinkedIn)."""
    add_detailed = Confirm.ask(
        "  Add detailed co-founder profiles? (improves founder-fit analysis)",
        default=True,
        console=console,
    )
    if not add_detailed:
        return

    while True:
        console.print(f"\n  [bold]Co-founder #{len(profile.cofounders) + 1}[/bold]")

        cofounder = None

        # Offer LinkedIn import if LLM provider available
        if provider is not None:
            method = _choose(
                "How would you like to add this co-founder?",
                {
                    "linkedin": "Import from LinkedIn",
                    "manual": "Enter manually",
                },
                default="manual",
            )
            if method == "linkedin":
                url = _ask("Co-founder's LinkedIn URL", required=True)
                result = _scrape_linkedin(provider, url)
                if result is not None:
                    page_text, css_data = result
                    with console.status(
                        "[bold cyan]Extracting co-founder profile...[/bold cyan]",
                        spinner="dots",
                    ):
                        try:
                            from launch_validator.scraper import extract_cofounder_from_linkedin
                            cofounder = extract_cofounder_from_linkedin(
                                page_text, provider, url, css_data=css_data,
                            )
                            console.print(f"  [green]Imported: {cofounder.name} — {cofounder.role}[/green]")
                        except Exception as e:
                            console.print(f"  [yellow]Extraction failed:[/yellow] {e}")

        if cofounder is None:
            cofounder = CofounderProfile()
            cofounder.name = _ask("Co-founder's name", required=True)
            cofounder.role = _ask("Role (e.g., CTO, COO, CPO)", default="")
            cofounder.technical_skills = ExperienceLevel(_choose(
                "Technical skills:",
                {"none": "None", "beginner": "Beginner", "intermediate": "Intermediate",
                 "advanced": "Advanced", "expert": "Expert"},
                default="beginner",
            ))
            cofounder.business_skills = ExperienceLevel(_choose(
                "Business skills:",
                {"none": "None", "beginner": "Beginner", "intermediate": "Intermediate",
                 "advanced": "Advanced", "expert": "Expert"},
                default="beginner",
            ))
            cofounder.domain_experience = _ask("Domain experience", default="")
            cofounder.years_of_experience = IntPrompt.ask(
                "  Years of experience", default=0, console=console
            )

        profile.cofounders.append(cofounder)
        console.print(f"  [green]Added co-founder: {cofounder.name}[/green]")

        if not Confirm.ask("  Add another co-founder?", default=False, console=console):
            break


def collect_idea(provider=None) -> StartupIdea:
    """Interactive idea collection, with optional website import."""
    console.print(Panel(
        "[bold]STEP 2: YOUR STARTUP IDEA[/bold]\n"
        "Describe your idea honestly. The more specific you are,\n"
        "the more useful the validation will be.\n"
        "[dim]Vague answers get vague results. Be brutally honest.[/dim]",
        border_style="magenta",
        padding=(1, 2),
    ))

    idea = StartupIdea()

    # Offer website import if LLM provider is available
    if provider is not None:
        use_website = Confirm.ask(
            "  Import startup details from a website?",
            default=False,
            console=console,
        )
        if use_website:
            url = _ask("Startup website URL (e.g. https://yourstartup.com)", required=True)
            try:
                from launch_validator.scraper import fetch_page, extract_idea_from_website
                with console.status("[bold cyan]Fetching website...[/bold cyan]", spinner="dots"):
                    page_text = fetch_page(url)
                with console.status("[bold cyan]Extracting startup details...[/bold cyan]", spinner="dots"):
                    idea = extract_idea_from_website(page_text, provider)
                console.print(f"  [green]Imported: {idea.name} — {idea.one_liner}[/green]")
                console.print("  [dim]Review and adjust the pre-filled values below.[/dim]\n")
            except ImportError as e:
                console.print(f"  [red]Error:[/red] {e}")
            except Exception as e:
                console.print(f"  [yellow]Could not extract from website:[/yellow] {e}")
                console.print("  [dim]Entering manually instead.[/dim]\n")

    idea.name = _ask("Idea name / working title", default=idea.name, required=True)
    idea.one_liner = _ask("One-liner: describe it in one sentence", default=idea.one_liner, required=True)

    console.print("\n  [dim]Now let's go deeper...[/dim]")

    idea.problem = _ask(
        "What PROBLEM are you solving? (Be specific — who has this pain and how bad is it?)",
        default=idea.problem,
        required=True,
    )
    idea.target_customer = _ask(
        "Who is your TARGET CUSTOMER? (Job title, company size, industry — not 'everyone')",
        default=idea.target_customer,
        required=True,
    )
    idea.solution = _ask(
        "What is your SOLUTION? (How does your product solve the problem?)",
        default=idea.solution,
        required=True,
    )
    idea.revenue_model = _ask(
        "How will you MAKE MONEY? (Subscription, transaction fee, licensing, etc. + pricing if known)",
        default=idea.revenue_model,
    )
    idea.unique_value_proposition = _ask(
        "What's your UNIQUE VALUE PROPOSITION? (Why are you 10x better than alternatives?)",
        default=idea.unique_value_proposition,
    )
    idea.existing_alternatives = _ask(
        "What ALTERNATIVES exist today? (Competitors, workarounds, or 'doing nothing')",
        default=idea.existing_alternatives,
    )
    idea.unfair_advantage = _ask(
        "What's your UNFAIR ADVANTAGE? (Unique expertise, data, network, or technology)",
    )

    idea.stage = _choose(
        "Current stage:",
        {"idea": "Just an idea", "mvp": "Building/built an MVP", "launched": "Already launched with users"},
        default=idea.stage if idea.stage in ("idea", "mvp", "launched") else "idea",
    )

    idea.market_size_estimate = _ask(
        "Market size estimate? (e.g., '$5B global market' or leave blank if unknown)",
    )
    idea.customer_validation = _ask(
        "Any customer validation so far? (interviews, waitlist signups, LOIs, pre-sales)",
    )

    return idea


# ── LLM Selection ───────────────────────────────────────────────────────────

def choose_analysis_mode() -> LLMConfig | None:
    """Let the user choose between rule-based and LLM-powered analysis.

    Returns:
        An LLMConfig if LLM mode is selected, or None for rule-based mode.
    """
    console.print(Panel(
        "[bold]ANALYSIS MODE[/bold]\n"
        "Choose how your idea will be analyzed.\n\n"
        "[bold cyan]Rule-based[/bold cyan]: Fast, deterministic, offline — uses built-in heuristics.\n"
        "[bold magenta]LLM-powered[/bold magenta]: Deep, nuanced analysis powered by an AI model.\n"
        "[dim]LLM mode requires an API key (cloud) or Ollama running locally.[/dim]",
        border_style="cyan",
        padding=(1, 2),
    ))

    mode = _choose(
        "Analysis mode:",
        {
            "rules": "Rule-based (offline, no API key needed)",
            "llm": "LLM-powered (cloud or local)",
        },
        default="rules",
    )

    if mode == "rules":
        return None

    # Provider selection
    provider_key = _choose(
        "Choose your LLM provider:",
        {
            "openai": "OpenAI (GPT-4o)",
            "anthropic": "Anthropic (Claude)",
            "google": "Google (Gemini)",
            "ollama": "Ollama (local models, no API key)",
        },
        default="openai",
    )
    provider_type = LLMProviderType(provider_key)

    # API key — Ollama doesn't need one
    api_key = ""
    ollama_host = ""
    if provider_type == LLMProviderType.OLLAMA:
        ollama_host = _ask(
            "Ollama host (default: http://localhost:11434)",
            default="",
        )
    else:
        env_var = API_KEY_ENV_VARS[provider_type]
        api_key = os.environ.get(env_var, "").strip()

        if api_key:
            console.print(f"  [green]Using API key from ${env_var}[/green]")
        else:
            api_key = _ask(
                f"Enter your {provider_type.value.title()} API key (or set ${env_var})",
                required=True,
            )

    # Optional model override
    from launch_validator.llm.config import DEFAULT_MODELS
    default_model = DEFAULT_MODELS[provider_type]
    model = _ask(f"Model name (default: {default_model})", default="")

    # Cache toggle (on by default)
    use_cache = Confirm.ask(
        "  Enable response caching? (speeds up repeated runs)",
        default=True,
        console=console,
    )

    return LLMConfig(
        provider=provider_type,
        api_key=api_key,
        model=model,
        use_cache=use_cache,
        ollama_host=ollama_host,
    )


# ── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    """Entry point for the CLI."""
    console.print(Panel(
        Text.from_markup(
            "[bold]LAUNCH VALIDATOR[/bold]\n"
            "[dim]Comprehensive Startup Idea Validation[/dim]\n\n"
            "This tool will [bold]challenge your assumptions[/bold], [bold]stress-test your idea[/bold],\n"
            "and give you an honest assessment of viability.\n\n"
            "[yellow]Finding problems early is a gift.[/yellow]\n"
            "[dim]Better to discover flaws now than after months of building.[/dim]"
        ),
        border_style="bold blue",
        padding=(1, 3),
    ))

    try:
        llm_config = choose_analysis_mode()

        # Create provider early so it can be used for scraping during collection
        provider = None
        if llm_config is not None:
            from launch_validator.llm.providers import create_provider
            from launch_validator.llm_engine import validate_with_llm

            try:
                provider = create_provider(llm_config)
            except ImportError as e:
                console.print(f"\n  [red]Error:[/red] {e}")
                console.print("  [dim]LLM features disabled. Falling back to rule-based analysis.[/dim]\n")
                llm_config = None

        profile = collect_profile(provider)
        idea = collect_idea(provider)

        console.print("\n")

        if llm_config is not None and provider is not None:
            with console.status(
                f"[bold cyan]Running LLM-powered analysis via {provider.name}...[/bold cyan]",
                spinner="dots",
            ):
                try:
                    report = validate_with_llm(idea, profile, provider)
                except Exception as e:
                    console.print(f"\n  [red]LLM analysis failed:[/red] {e}")
                    console.print("  [dim]Falling back to rule-based analysis.[/dim]\n")
                    with console.status("[bold cyan]Running rule-based analysis...[/bold cyan]", spinner="dots"):
                        report = validate(idea, profile)
        else:
            with console.status("[bold cyan]Running rule-based analysis...[/bold cyan]", spinner="dots"):
                report = validate(idea, profile)

        console.print("\n")
        print_report(report, console)

        # Save report
        if Confirm.ask("\n  Save validation report as Markdown?", default=True, console=console):
            path = save_report(report)
            console.print(f"\n  [green]Report saved to:[/green] [bold]{path}[/bold]")

        console.print("\n  [dim]Remember: finding problems early is a gift. Good luck![/dim]\n")

    except KeyboardInterrupt:
        console.print("\n\n  [dim]Validation cancelled. Come back when you're ready to be challenged.[/dim]\n")
        sys.exit(0)


if __name__ == "__main__":
    main()

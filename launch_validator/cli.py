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

def collect_profile() -> UserProfile:
    """Interactive profile collection."""
    console.print(Panel(
        "[bold]STEP 1: YOUR PROFILE[/bold]\n"
        "We need to understand YOU to assess founder-idea fit.\n"
        "Your skills, experience, and resources shape what you can realistically execute.",
        border_style="blue",
        padding=(1, 2),
    ))

    profile = UserProfile()
    profile.name = _ask("Your name", default="")

    profile.technical_skills = ExperienceLevel(_choose(
        "Technical skills (coding, architecture, devops):",
        {"none": "None — I can't code", "beginner": "Beginner — basic scripting or no-code tools",
         "intermediate": "Intermediate — can build simple apps", "advanced": "Advanced — full-stack developer",
         "expert": "Expert — senior engineer / CTO level"},
        default="beginner",
    ))

    profile.business_skills = ExperienceLevel(_choose(
        "Business skills (sales, marketing, strategy, finance):",
        {"none": "None — no business experience", "beginner": "Beginner — read some books/courses",
         "intermediate": "Intermediate — managed projects or small teams",
         "advanced": "Advanced — led business functions / founded before",
         "expert": "Expert — serial entrepreneur / executive"},
        default="beginner",
    ))

    profile.domain_experience = _ask("What industry/domain do you know best?", default="")
    profile.years_of_experience = IntPrompt.ask("  Years of professional experience", default=0, console=console)

    profile.ambitions = _ask(
        "What's your big ambition? (e.g., 'build a $1M ARR business', 'quit my job', 'change healthcare')",
        default="",
    )

    profile.available_budget = _ask_float("Available budget for this idea (USD)", default=0)
    profile.runway_months = IntPrompt.ask(
        "  How many months can you sustain yourself without income from this?",
        default=0,
        console=console,
    )

    profile.time_commitment = TimeCommitment(_choose(
        "Time you can commit:",
        {"side_project": "Side project (<10 hrs/week)", "part_time": "Part-time (10-30 hrs/week)",
         "full_time": "Full-time (30-50 hrs/week)", "all_in": "All-in (50+ hrs/week)"},
        default="side_project",
    ))

    profile.risk_tolerance = RiskTolerance(_choose(
        "Risk tolerance:",
        {"low": "Low — I need stability and safety",
         "medium": "Medium — willing to take calculated risks",
         "high": "High — comfortable with big bets and uncertainty"},
        default="medium",
    ))

    profile.has_cofounders = Confirm.ask("  Do you have a co-founder?", default=False, console=console)
    if profile.has_cofounders:
        profile.cofounder_skills = _ask("Co-founder's key skills (e.g., 'technical, backend, ML')")

    profile.network_strength = _ask(
        "Describe your professional network (e.g., 'strong in fintech', 'mostly developers', 'limited')",
        default="",
    )

    return profile


def collect_idea() -> StartupIdea:
    """Interactive idea collection."""
    console.print(Panel(
        "[bold]STEP 2: YOUR STARTUP IDEA[/bold]\n"
        "Describe your idea honestly. The more specific you are,\n"
        "the more useful the validation will be.\n"
        "[dim]Vague answers get vague results. Be brutally honest.[/dim]",
        border_style="magenta",
        padding=(1, 2),
    ))

    idea = StartupIdea()
    idea.name = _ask("Idea name / working title", required=True)
    idea.one_liner = _ask("One-liner: describe it in one sentence", required=True)

    console.print("\n  [dim]Now let's go deeper...[/dim]")

    idea.problem = _ask(
        "What PROBLEM are you solving? (Be specific — who has this pain and how bad is it?)",
        required=True,
    )
    idea.target_customer = _ask(
        "Who is your TARGET CUSTOMER? (Job title, company size, industry — not 'everyone')",
        required=True,
    )
    idea.solution = _ask(
        "What is your SOLUTION? (How does your product solve the problem?)",
        required=True,
    )
    idea.revenue_model = _ask(
        "How will you MAKE MONEY? (Subscription, transaction fee, licensing, etc. + pricing if known)",
    )
    idea.unique_value_proposition = _ask(
        "What's your UNIQUE VALUE PROPOSITION? (Why are you 10x better than alternatives?)",
    )
    idea.existing_alternatives = _ask(
        "What ALTERNATIVES exist today? (Competitors, workarounds, or 'doing nothing')",
    )
    idea.unfair_advantage = _ask(
        "What's your UNFAIR ADVANTAGE? (Unique expertise, data, network, or technology)",
    )

    idea.stage = _choose(
        "Current stage:",
        {"idea": "Just an idea", "mvp": "Building/built an MVP", "launched": "Already launched with users"},
        default="idea",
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
        profile = collect_profile()
        idea = collect_idea()

        console.print("\n")

        if llm_config is not None:
            # LLM-powered analysis
            from launch_validator.llm.providers import create_provider
            from launch_validator.llm_engine import validate_with_llm

            try:
                provider = create_provider(llm_config)
            except ImportError as e:
                console.print(f"\n  [red]Error:[/red] {e}")
                console.print("  [dim]Falling back to rule-based analysis.[/dim]\n")
                llm_config = None

        if llm_config is not None:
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

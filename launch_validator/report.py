"""Report generator — terminal (Rich) and Markdown output."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from launch_validator.models import (
    Severity,
    ValidationReport,
    Verdict,
)


# ── Helpers ──────────────────────────────────────────────────────────────────

VERDICT_STYLES = {
    Verdict.GO: ("bold green", "GO"),
    Verdict.CONDITIONAL_GO: ("bold yellow", "CONDITIONAL GO"),
    Verdict.RISKY: ("bold rgb(255,165,0)", "RISKY"),
    Verdict.NO_GO: ("bold red", "NO-GO"),
}

SEVERITY_STYLES = {
    Severity.FATAL: ("bold red", "FATAL"),
    Severity.SERIOUS: ("bold yellow", "SERIOUS"),
    Severity.CAUTION: ("dim yellow", "CAUTION"),
}


def _score_color(score: float, max_val: float = 10) -> str:
    ratio = score / max_val if max_val else 0
    if ratio >= 0.7:
        return "green"
    if ratio >= 0.4:
        return "yellow"
    return "red"


def _bar(score: float, max_val: float = 10, width: int = 20) -> str:
    filled = int((score / max_val) * width) if max_val else 0
    return "█" * filled + "░" * (width - filled)


# ── Terminal Report ──────────────────────────────────────────────────────────

def print_report(report: ValidationReport, console: Console | None = None) -> None:
    """Print the full validation report to the terminal using Rich."""
    c = console or Console()

    # ─── Header ───
    style, label = VERDICT_STYLES[report.verdict]
    score_color = _score_color(report.overall_score, 100)

    header = Text()
    header.append("  LAUNCH VALIDATOR  ", style="bold white on rgb(30,30,30)")
    header.append("  Startup Idea Validation Report\n\n", style="dim")
    header.append(f"  Idea: ", style="dim")
    header.append(f"{report.idea.name or report.idea.one_liner}\n", style="bold")
    header.append(f"  Founder: ", style="dim")
    header.append(f"{report.profile.name or 'Anonymous'}\n", style="bold")
    header.append(f"  Date: ", style="dim")
    header.append(f"{datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n\n", style="")
    header.append(f"  Overall Score: ", style="dim")
    header.append(f"{report.overall_score}/100", style=f"bold {score_color}")
    header.append(f"  │  Verdict: ", style="dim")
    header.append(f"{label}", style=style)

    c.print(Panel(header, title="[bold]VALIDATION RESULTS[/bold]", border_style="blue", padding=(1, 2)))

    # ─── Verdict Summary ───
    c.print(Panel(report.verdict_summary, title="[bold]Verdict Summary[/bold]", border_style=style.split()[-1]))
    c.print()

    # ─── Dimension Scores ───
    table = Table(title="Dimension Scores", box=box.ROUNDED, show_lines=True)
    table.add_column("Dimension", style="bold", min_width=22)
    table.add_column("Score", justify="center", min_width=8)
    table.add_column("Bar", min_width=22)
    table.add_column("Weight", justify="center", min_width=8)

    for d in report.dimension_scores:
        color = _score_color(d.score)
        table.add_row(
            d.name,
            f"[{color}]{d.score}/10[/{color}]",
            f"[{color}]{_bar(d.score)}[/{color}]",
            f"{d.weight:.0%}",
        )
    c.print(table)
    c.print()

    # ─── Red Flags ───
    if report.red_flags:
        c.print(Panel("[bold]RED FLAGS DETECTED[/bold]", border_style="red"))
        for flag in report.red_flags:
            sev_style, sev_label = SEVERITY_STYLES[flag.severity]
            c.print(f"  [{sev_style}][{sev_label}][/{sev_style}] [bold]{flag.title}[/bold] ({flag.category})")
            c.print(f"    {flag.description}")
            if flag.mitigation:
                c.print(f"    [green]→ Mitigation:[/green] {flag.mitigation}")
            c.print()

    # ─── Devil's Advocate Challenge Questions ───
    c.print(Panel("[bold]DEVIL'S ADVOCATE — Questions You Must Answer[/bold]", border_style="magenta"))
    for i, q in enumerate(report.challenge_questions, 1):
        c.print(f"  [bold magenta]{i}.[/bold magenta] [bold]{q.question}[/bold]")
        c.print(f"     [dim]Why it matters:[/dim] {q.why_it_matters}")
        c.print(f"     [red]Risk if unanswered:[/red] {q.risk_if_unanswered}")
        c.print()

    # ─── Market Analysis ───
    c.print(Panel("[bold]MARKET ANALYSIS[/bold]", border_style="cyan"))
    c.print(f"  [bold]TAM:[/bold] {report.market_analysis.tam_description}")
    c.print(f"  [bold]SAM:[/bold] {report.market_analysis.sam_description}")
    c.print(f"  [bold]SOM:[/bold] {report.market_analysis.som_description}")
    c.print()

    if report.market_analysis.growth_signals:
        c.print("  [bold green]Growth Signals:[/bold green]")
        for sig in report.market_analysis.growth_signals:
            c.print(f"    [green]+[/green] {sig}")
        c.print()

    if report.market_analysis.headwinds:
        c.print("  [bold red]Headwinds:[/bold red]")
        for hw in report.market_analysis.headwinds:
            c.print(f"    [red]-[/red] {hw}")
        c.print()

    if report.market_analysis.competitors:
        c.print("  [bold]Competitive Landscape:[/bold]")
        for comp in report.market_analysis.competitors:
            c.print(f"    [bold]{comp.name}[/bold]: {comp.description}")
            if comp.differentiation_gap:
                c.print(f"      [yellow]Gap:[/yellow] {comp.differentiation_gap}")
        c.print()

    # ─── Founder Fit ───
    fit = report.founder_fit
    fit_color = _score_color(fit.overall_fit_score)
    c.print(Panel(
        f"[bold]Overall Fit Score:[/bold] [{fit_color}]{fit.overall_fit_score}/10[/{fit_color}]  {_bar(fit.overall_fit_score)}",
        title="[bold]FOUNDER-IDEA FIT[/bold]",
        border_style="blue",
    ))
    if fit.strengths:
        c.print("  [bold green]Strengths:[/bold green]")
        for s in fit.strengths:
            c.print(f"    [green]+[/green] {s}")
    if fit.gaps:
        c.print("  [bold yellow]Gaps:[/bold yellow]")
        for g in fit.gaps:
            c.print(f"    [yellow]![/yellow] {g}")
    if fit.risk_factors:
        c.print("  [bold red]Risk Factors:[/bold red]")
        for r in fit.risk_factors:
            c.print(f"    [red]-[/red] {r}")
    if fit.recommendations:
        c.print("  [bold]Recommendations:[/bold]")
        for rec in fit.recommendations:
            c.print(f"    → {rec}")
    c.print()

    # ─── Scale Stress Test ───
    c.print(Panel("[bold]SCALE STRESS TEST — What Breaks?[/bold]", border_style="yellow"))
    stress = report.scale_stress_test
    for label, items in [("2x", stress.scale_2x), ("10x", stress.scale_10x), ("100x", stress.scale_100x)]:
        if items:
            c.print(f"  [bold yellow]At {label} scale:[/bold yellow]")
            for item in items:
                c.print(f"    ⚡ {item}")
            c.print()

    # ─── Unit Economics ───
    c.print(Panel("[bold]UNIT ECONOMICS ANALYSIS[/bold]", border_style="green"))
    econ = report.unit_economics
    for label, val in [
        ("Est. CAC", econ.estimated_cac),
        ("Est. LTV", econ.estimated_ltv),
        ("LTV:CAC Ratio", econ.ltv_cac_ratio),
        ("Gross Margin", econ.gross_margin_estimate),
        ("Break-Even", econ.breakeven_analysis),
    ]:
        c.print(f"  [bold]{label}:[/bold] {val}")
    c.print(f"\n  [bold]Verdict:[/bold] {econ.verdict}")
    c.print()

    # ─── MVP Recommendation ───
    mvp = report.mvp_recommendation
    c.print(Panel("[bold]MVP RECOMMENDATION — Build Less, Learn More[/bold]", border_style="magenta"))
    c.print(f"  [bold]Core Hypothesis:[/bold] {mvp.core_hypothesis}")
    c.print(f"  [bold]Timeline:[/bold] {mvp.suggested_timeline}")
    c.print(f"  [bold]Estimated Cost:[/bold] {mvp.estimated_cost}")
    c.print()

    c.print("  [bold green]Must-Have Features:[/bold green]")
    for f in mvp.must_have_features:
        c.print(f"    [green]✓[/green] {f}")
    c.print()

    c.print("  [bold red]Explicitly OUT of Scope (v1):[/bold red]")
    for f in mvp.explicitly_out_of_scope:
        c.print(f"    [red]✗[/red] {f}")
    c.print()

    if mvp.wizard_of_oz_opportunities:
        c.print("  [bold yellow]Wizard of Oz Opportunities (fake it before building):[/bold yellow]")
        for f in mvp.wizard_of_oz_opportunities:
            c.print(f"    [yellow]⚙[/yellow] {f}")
        c.print()

    c.print("  [bold]Success Metrics:[/bold]")
    for m in mvp.success_metrics:
        c.print(f"    📊 {m}")
    c.print()

    # ─── Strengths / Challenges / Next Steps ───
    c.print(Panel("[bold]SUMMARY & NEXT STEPS[/bold]", border_style="blue"))

    if report.strengths:
        c.print("  [bold green]Key Strengths:[/bold green]")
        for s in report.strengths:
            c.print(f"    [green]+[/green] {s}")
        c.print()

    if report.critical_challenges:
        c.print("  [bold red]Critical Challenges:[/bold red]")
        for ch in report.critical_challenges:
            c.print(f"    [red]![/red] {ch}")
        c.print()

    if report.next_steps:
        c.print("  [bold]Prioritized Next Steps:[/bold]")
        for i, step in enumerate(report.next_steps, 1):
            c.print(f"    [bold]{i}.[/bold] {step}")
        c.print()

    # ─── References ───
    if report.references:
        c.print(Panel("[bold]REFERENCES & SOURCES[/bold]", border_style="dim"))
        for ref in report.references:
            url_part = f"  [link={ref.url}]{ref.url}[/link]" if ref.url else ""
            detail_part = f" — {ref.detail}" if ref.detail else ""
            c.print(f"  [bold dim]\\[{ref.id}][/bold dim] [bold]{ref.source}[/bold]{detail_part}")
            if url_part:
                c.print(f"      {url_part}")
        c.print()


# ── Markdown Report ──────────────────────────────────────────────────────────

def generate_markdown(report: ValidationReport) -> str:
    """Generate a full Markdown report."""
    lines: list[str] = []
    a = lines.append

    _, label = VERDICT_STYLES[report.verdict]

    a(f"# Launch Validator — {report.idea.name or report.idea.one_liner}")
    a("")
    a(f"**Founder:** {report.profile.name or 'Anonymous'}  ")
    a(f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ")
    a(f"**Overall Score:** {report.overall_score}/100  ")
    a(f"**Verdict:** {label}")
    a("")
    a(f"> {report.verdict_summary}")
    a("")

    # Dimension Scores
    a("## Dimension Scores")
    a("")
    a("| Dimension | Score | Weight |")
    a("|-----------|-------|--------|")
    for d in report.dimension_scores:
        a(f"| {d.name} | {d.score}/10 | {d.weight:.0%} |")
    a("")

    # Dimension recommendations
    for d in report.dimension_scores:
        if d.recommendations:
            a(f"### {d.name}")
            a(f"*{d.reasoning}*")
            a("")
            for r in d.recommendations:
                a(f"- {r}")
            a("")

    # Red Flags
    if report.red_flags:
        a("## Red Flags")
        a("")
        for flag in report.red_flags:
            _, sev_label = SEVERITY_STYLES[flag.severity]
            a(f"### [{sev_label}] {flag.title}")
            a(f"**Category:** {flag.category}  ")
            a(f"{flag.description}")
            if flag.mitigation:
                a(f"")
                a(f"**Mitigation:** {flag.mitigation}")
            a("")

    # Challenge Questions
    a("## Devil's Advocate — Questions You Must Answer")
    a("")
    for i, q in enumerate(report.challenge_questions, 1):
        a(f"### {i}. {q.question}")
        a(f"**Why it matters:** {q.why_it_matters}  ")
        a(f"**Risk if unanswered:** {q.risk_if_unanswered}")
        a("")

    # Market Analysis
    a("## Market Analysis")
    a("")
    a(f"**TAM:** {report.market_analysis.tam_description}  ")
    a(f"**SAM:** {report.market_analysis.sam_description}  ")
    a(f"**SOM:** {report.market_analysis.som_description}")
    a("")

    if report.market_analysis.growth_signals:
        a("### Growth Signals")
        for sig in report.market_analysis.growth_signals:
            a(f"- ✅ {sig}")
        a("")

    if report.market_analysis.headwinds:
        a("### Headwinds")
        for hw in report.market_analysis.headwinds:
            a(f"- ⚠️ {hw}")
        a("")

    if report.market_analysis.competitors:
        a("### Competitive Landscape")
        for comp in report.market_analysis.competitors:
            a(f"**{comp.name}**: {comp.description}")
            if comp.differentiation_gap:
                a(f"- Gap: {comp.differentiation_gap}")
            a("")

    # Founder Fit
    a("## Founder-Idea Fit")
    a(f"**Overall Fit Score:** {report.founder_fit.overall_fit_score}/10")
    a("")
    fit = report.founder_fit
    if fit.strengths:
        a("### Strengths")
        for s in fit.strengths:
            a(f"- {s}")
        a("")
    if fit.gaps:
        a("### Gaps")
        for g in fit.gaps:
            a(f"- {g}")
        a("")
    if fit.risk_factors:
        a("### Risk Factors")
        for r in fit.risk_factors:
            a(f"- {r}")
        a("")
    if fit.recommendations:
        a("### Recommendations")
        for rec in fit.recommendations:
            a(f"- {rec}")
        a("")

    # Scale Stress Test
    a("## Scale Stress Test")
    a("")
    stress = report.scale_stress_test
    for label, items in [("2x", stress.scale_2x), ("10x", stress.scale_10x), ("100x", stress.scale_100x)]:
        if items:
            a(f"### At {label} Scale")
            for item in items:
                a(f"- {item}")
            a("")

    # Unit Economics
    a("## Unit Economics")
    a("")
    econ = report.unit_economics
    a(f"**Est. CAC:** {econ.estimated_cac}  ")
    a(f"**Est. LTV:** {econ.estimated_ltv}  ")
    a(f"**LTV:CAC:** {econ.ltv_cac_ratio}  ")
    a(f"**Gross Margin:** {econ.gross_margin_estimate}  ")
    a(f"**Break-Even:** {econ.breakeven_analysis}")
    a("")
    a(f"**Verdict:** {econ.verdict}")
    a("")

    # MVP
    mvp = report.mvp_recommendation
    a("## MVP Recommendation")
    a("")
    a(f"**Core Hypothesis:** {mvp.core_hypothesis}  ")
    a(f"**Timeline:** {mvp.suggested_timeline}  ")
    a(f"**Est. Cost:** {mvp.estimated_cost}")
    a("")

    a("### Must-Have Features")
    for f in mvp.must_have_features:
        a(f"- ✅ {f}")
    a("")

    a("### Out of Scope (v1)")
    for f in mvp.explicitly_out_of_scope:
        a(f"- ❌ {f}")
    a("")

    if mvp.wizard_of_oz_opportunities:
        a("### Wizard of Oz Opportunities")
        for f in mvp.wizard_of_oz_opportunities:
            a(f"- 🎭 {f}")
        a("")

    a("### Success Metrics")
    for m in mvp.success_metrics:
        a(f"- {m}")
    a("")

    # Summary
    a("## Summary & Next Steps")
    a("")
    if report.strengths:
        a("### Strengths")
        for s in report.strengths:
            a(f"- {s}")
        a("")
    if report.critical_challenges:
        a("### Critical Challenges")
        for ch in report.critical_challenges:
            a(f"- {ch}")
        a("")
    if report.next_steps:
        a("### Prioritized Next Steps")
        for i, step in enumerate(report.next_steps, 1):
            a(f"{i}. {step}")
        a("")

    # References
    if report.references:
        a("## References & Sources")
        a("")
        for ref in report.references:
            source_text = f"**{ref.source}**"
            if ref.url:
                source_text = f"[{ref.source}]({ref.url})"
            detail_part = f" — {ref.detail}" if ref.detail else ""
            a(f"[{ref.id}] {source_text}{detail_part}  ")
        a("")

    a("---")
    a("*Generated by [LaunchValidator](https://github.com/avilog/LaunchValidator)*")
    return "\n".join(lines)


def save_report(report: ValidationReport, output_dir: str = ".ideas") -> str:
    """Save the Markdown report to a file and return the path."""
    name = (report.idea.name or "untitled").lower().replace(" ", "-")
    # Keep only alphanumeric and hyphens
    name = "".join(c for c in name if c.isalnum() or c == "-")
    name = name.strip("-") or "untitled"

    dir_path = os.path.join(output_dir, name)
    os.makedirs(dir_path, exist_ok=True)

    file_path = os.path.join(dir_path, "validation.md")
    content = generate_markdown(report)

    with open(file_path, "w") as f:
        f.write(content)

    return file_path

"""Market & competitive analysis module."""

from __future__ import annotations

from launch_validator.models import CompetitorInsight, MarketAnalysis, StartupIdea


def _infer_market_signals(idea: StartupIdea) -> tuple[list[str], list[str]]:
    """Infer growth signals and headwinds from idea characteristics."""
    growth_signals: list[str] = []
    headwinds: list[str] = []

    text = f"{idea.problem} {idea.solution} {idea.target_customer} {idea.market_size_estimate}".lower()

    # Growth signals
    growth_keywords = {
        "remote": "Remote work trends expanding addressable market",
        "ai": "AI adoption accelerating across industries",
        "automation": "Automation demand growing as labor costs rise",
        "saas": "SaaS model proven with predictable recurring revenue",
        "mobile": "Mobile-first behavior now dominant globally",
        "sustainability": "Sustainability initiatives receiving increased corporate and government funding",
        "health": "Healthcare and wellness spending growing steadily",
        "education": "EdTech market expanding with shift to digital learning",
        "creator": "Creator economy growing rapidly with new monetization tools",
        "fintech": "Financial services digitization accelerating globally",
        "ecommerce": "E-commerce penetration still growing year-over-year",
        "cybersecurity": "Cybersecurity spending increasing due to rising threats",
    }
    for keyword, signal in growth_keywords.items():
        if keyword in text:
            growth_signals.append(signal)

    # Headwinds
    headwind_keywords = {
        "crypto": "Cryptocurrency market facing regulatory uncertainty and trust issues",
        "blockchain": "Blockchain adoption slower than projected; enterprise skepticism persists",
        "social media": "Social media market dominated by entrenched players with massive network effects",
        "hardware": "Hardware businesses face high upfront costs and long development cycles",
        "marketplace": "Marketplace models require solving the chicken-and-egg problem",
        "luxury": "Luxury market vulnerable to economic downturns",
        "advertising": "Ad-supported models face declining CPMs and rising ad-blocker usage",
        "consumer": "Consumer apps face brutal acquisition costs and retention challenges",
    }
    for keyword, headwind in headwind_keywords.items():
        if keyword in text:
            headwinds.append(headwind)

    # Structural headwinds from idea data
    if not idea.customer_validation.strip():
        headwinds.append("No customer validation data — market demand is unproven")
    if not idea.existing_alternatives.strip():
        headwinds.append("No competitive landscape research — market dynamics unclear")

    if not growth_signals:
        growth_signals.append("Insufficient information to identify specific growth tailwinds")

    return growth_signals, headwinds


def _analyze_competitors(idea: StartupIdea) -> list[CompetitorInsight]:
    """Generate competitor analysis framework from idea data."""
    competitors: list[CompetitorInsight] = []
    alts = idea.existing_alternatives.strip()

    if not alts:
        competitors.append(CompetitorInsight(
            name="Status Quo / Manual Process",
            description="The current way customers solve this problem (spreadsheets, manual work, existing tools).",
            strengths=["Zero switching cost", "Already embedded in workflows", "Free or already paid for"],
            weaknesses=["Likely inefficient", "Error-prone", "Doesn't scale"],
            differentiation_gap="You must prove your solution is 10x better than 'good enough' workarounds.",
        ))
        return competitors

    # Parse comma or newline-separated alternatives
    alt_names = [a.strip() for a in alts.replace("\n", ",").split(",") if a.strip()]
    for name in alt_names[:5]:  # cap at 5
        competitors.append(CompetitorInsight(
            name=name,
            description=f"Existing alternative identified by founder.",
            strengths=["Established presence in market", "Existing user base and brand recognition"],
            weaknesses=["May have feature gaps that create opportunity"],
            differentiation_gap=(
                f"Clearly articulate why customers would switch FROM {name} TO your solution. "
                f"What specific pain does {name} leave unresolved?"
            ),
        ))

    # Always add status quo
    competitors.append(CompetitorInsight(
        name="Doing Nothing / Status Quo",
        description="The option of simply not solving the problem or continuing current workarounds.",
        strengths=["No cost", "No effort", "No learning curve"],
        weaknesses=["Pain continues", "Inefficiency remains"],
        differentiation_gap="Your biggest competitor is always inertia. Why will customers ACT now?",
    ))

    return competitors


def analyze_market(idea: StartupIdea) -> MarketAnalysis:
    """Generate market analysis from idea data."""
    growth_signals, headwinds = _infer_market_signals(idea)
    competitors = _analyze_competitors(idea)

    # TAM/SAM/SOM guidance
    tam = idea.market_size_estimate.strip() if idea.market_size_estimate.strip() else (
        "Not estimated. Research the total market size for your problem space using "
        "industry reports (Statista, IBISWorld, Grand View Research)."
    )

    return MarketAnalysis(
        tam_description=f"Total Addressable Market: {tam}",
        sam_description=(
            "Serviceable Addressable Market: The portion of TAM reachable with your "
            "current business model, geography, and go-to-market approach. Typically 10-30% of TAM."
        ),
        som_description=(
            "Serviceable Obtainable Market: What you can realistically capture in years 1-3. "
            "Be honest — for most startups, this is <1% of TAM initially."
        ),
        growth_signals=growth_signals,
        headwinds=headwinds,
        competitors=competitors,
    )

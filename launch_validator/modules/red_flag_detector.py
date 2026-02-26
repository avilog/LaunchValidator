"""Red flag detection engine — scans idea + profile for known failure patterns."""

from __future__ import annotations

from launch_validator.data.red_flags import (
    CAUTION_RED_FLAGS,
    FATAL_RED_FLAGS,
    SERIOUS_RED_FLAGS,
)
from launch_validator.models import (
    RedFlag,
    Severity,
    StartupIdea,
    UserProfile,
)


def _build_searchable_text(idea: StartupIdea, profile: UserProfile) -> str:
    """Combine all text fields into one lowercase blob for keyword matching."""
    fields = [
        idea.name, idea.one_liner, idea.problem, idea.target_customer,
        idea.solution, idea.revenue_model, idea.unique_value_proposition,
        idea.existing_alternatives, idea.unfair_advantage, idea.stage,
        idea.market_size_estimate, idea.customer_validation,
        profile.domain_experience, profile.ambitions, profile.cofounder_skills,
        profile.network_strength,
    ]
    return " ".join(f.lower() for f in fields if f)


def _match_flags(
    text: str,
    flag_defs: list[dict],
    severity: Severity,
) -> list[RedFlag]:
    flags: list[RedFlag] = []
    for defn in flag_defs:
        for trigger in defn["triggers"]:
            if trigger in text:
                flags.append(RedFlag(
                    severity=severity,
                    category=defn["category"],
                    title=defn["title"],
                    description=defn["description"],
                    mitigation=defn["mitigation"],
                ))
                break  # one match per flag definition is enough
    return flags


def _structural_flags(idea: StartupIdea, profile: UserProfile) -> list[RedFlag]:
    """Detect red flags from structural data, not just keyword matching."""
    flags: list[RedFlag] = []

    # No problem statement
    if not idea.problem.strip():
        flags.append(RedFlag(
            severity=Severity.FATAL,
            category="product",
            title="No Problem Defined",
            description="You haven't articulated the problem you're solving. Without a clear problem, there is no startup.",
            mitigation="Write a one-sentence problem statement: 'For [customer], [problem] is painful because [reason].'",
        ))

    # No target customer
    if not idea.target_customer.strip():
        flags.append(RedFlag(
            severity=Severity.FATAL,
            category="market",
            title="No Target Customer Defined",
            description="Without a specific target customer, you can't validate demand, set pricing, or design features.",
            mitigation="Define your beachhead customer: who feels this pain MOST and will pay FIRST?",
        ))

    # No revenue model
    if not idea.revenue_model.strip():
        flags.append(RedFlag(
            severity=Severity.SERIOUS,
            category="financial",
            title="Revenue Model Missing",
            description="You have no stated plan for making money. Revenue models should be hypothesized early.",
            mitigation="Pick one: SaaS subscription, transaction fee, usage-based, marketplace cut, or licensing.",
        ))

    # No customer validation + no alternatives listed
    if not idea.customer_validation.strip() and not idea.existing_alternatives.strip():
        flags.append(RedFlag(
            severity=Severity.SERIOUS,
            category="product",
            title="No Evidence of Market Research",
            description="You haven't described any customer validation or existing alternatives. This suggests the idea is untested.",
            mitigation="Talk to 10 potential customers this week. Document their exact words about the problem.",
        ))

    # Runway too short
    if 0 < profile.runway_months < 6:
        flags.append(RedFlag(
            severity=Severity.SERIOUS,
            category="financial",
            title=f"Dangerously Short Runway ({profile.runway_months} months)",
            description="Less than 6 months of runway leaves almost no room for iteration. Most startups need 12-18 months to find PMF.",
            mitigation="Extend runway through savings, part-time income, grants, or pre-seed funding before going all-in.",
        ))

    # Solo founder + no technical skills + complex idea
    if (not profile.has_cofounders
            and profile.technical_skills.value in ("none", "beginner")
            and any(kw in idea.solution.lower() for kw in ["ai", "machine learning", "blockchain", "platform", "marketplace"])):
        flags.append(RedFlag(
            severity=Severity.SERIOUS,
            category="team",
            title="Solo Non-Technical Founder on Complex Tech Product",
            description="Building AI/ML, blockchain, or platform products as a solo non-technical founder is extremely high risk.",
            mitigation="Find a technical co-founder or validate demand with a no-code prototype first.",
        ))

    # Zero budget
    if profile.available_budget <= 0 and profile.time_commitment.value in ("side_project", "part_time"):
        flags.append(RedFlag(
            severity=Severity.CAUTION,
            category="financial",
            title="No Budget and Limited Time",
            description="With no money and limited time, progress will be very slow. You may lose momentum before gaining traction.",
            mitigation="Consider bootstrapping strategies: pre-sales, consulting-to-product, or a partner with complementary resources.",
        ))

    return flags


def detect_red_flags(idea: StartupIdea, profile: UserProfile) -> list[RedFlag]:
    """Run full red flag scan. Returns flags sorted by severity (fatal first)."""
    text = _build_searchable_text(idea, profile)

    flags: list[RedFlag] = []
    flags.extend(_match_flags(text, FATAL_RED_FLAGS, Severity.FATAL))
    flags.extend(_match_flags(text, SERIOUS_RED_FLAGS, Severity.SERIOUS))
    flags.extend(_match_flags(text, CAUTION_RED_FLAGS, Severity.CAUTION))
    flags.extend(_structural_flags(idea, profile))

    # Deduplicate by title
    seen: set[str] = set()
    unique: list[RedFlag] = []
    for f in flags:
        if f.title not in seen:
            seen.add(f.title)
            unique.append(f)

    # Sort: fatal → serious → caution
    severity_order = {Severity.FATAL: 0, Severity.SERIOUS: 1, Severity.CAUTION: 2}
    unique.sort(key=lambda f: severity_order[f.severity])
    return unique

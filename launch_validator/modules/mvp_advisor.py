"""MVP recommendation module — ruthlessly scoped, hypothesis-driven.

Inspired by critical-briefs' app-brief approach: "Can you cut that? Can you fake it?"
"""

from __future__ import annotations

from launch_validator.models import MVPRecommendation, StartupIdea, UserProfile, TimeCommitment


def recommend_mvp(idea: StartupIdea, profile: UserProfile) -> MVPRecommendation:
    """Generate MVP recommendation based on idea and founder profile."""
    text = f"{idea.solution} {idea.problem} {idea.revenue_model}".lower()

    # Core hypothesis
    hypothesis = (
        f"If we solve '{idea.problem or 'the stated problem'}' for "
        f"'{idea.target_customer or 'our target customer'}', "
        f"they will pay for it via {idea.revenue_model or 'a to-be-determined model'}."
    )

    # Must-have features — always minimal
    must_haves: list[str] = [
        "Core value delivery: the ONE feature that solves the primary problem",
        "User onboarding: simplest possible path from signup to value",
        "Payment/pricing: ability to charge (even if manual invoicing)",
    ]

    # Out of scope — the critical list
    out_of_scope: list[str] = [
        "Admin dashboard (use database queries or a tool like Retool)",
        "Email notification system (send manually for first 50 users)",
        "Analytics dashboard (use Mixpanel/PostHog free tier)",
        "Multi-language support (pick one language, expand later)",
        "Native mobile apps (use responsive web first)",
        "Custom authentication (use Auth0, Clerk, or Firebase Auth)",
        "Advanced search/filtering (simple list or basic search is fine for v1)",
        "Social features (comments, likes, sharing — add only if core to hypothesis)",
        "Integrations with third-party tools (build manually, automate later)",
    ]

    # Wizard of Oz opportunities
    wizard_of_oz: list[str] = [
        "Manually match/recommend instead of building an algorithm",
        "Use a spreadsheet as your database for the first 20 customers",
        "Respond to support requests personally instead of building a help center",
        "Send emails manually (or with simple Mailchimp) instead of building automated workflows",
    ]

    if "ai" in text or "machine learning" in text:
        wizard_of_oz.append("Use human judgment instead of ML for the first 100 predictions — validate that the OUTPUT is valuable before automating the PROCESS")
        out_of_scope.append("Custom ML model training (use existing APIs: OpenAI, Claude, Hugging Face)")

    if "marketplace" in text:
        must_haves.append("Supply seeding: manually recruit 20-50 initial providers/sellers")
        wizard_of_oz.append("Manually match buyers and sellers via email/WhatsApp before building matching algorithms")
        out_of_scope.append("Automated dispute resolution (handle manually for first 100 transactions)")

    # Timeline based on profile
    if profile.time_commitment in (TimeCommitment.ALL_IN, TimeCommitment.FULL_TIME):
        if profile.technical_skills.value in ("advanced", "expert"):
            timeline = "4-6 weeks to testable MVP"
        elif profile.technical_skills.value == "intermediate":
            timeline = "6-8 weeks to testable MVP"
        else:
            timeline = "8-12 weeks to testable MVP (including learning curve or co-founder search)"
    elif profile.time_commitment == TimeCommitment.PART_TIME:
        timeline = "8-14 weeks to testable MVP (part-time pace)"
    else:
        timeline = "12-20 weeks to testable MVP (side-project pace — consider dedicating more time)"

    # Cost estimate
    if profile.technical_skills.value in ("advanced", "expert") or (
        profile.has_cofounders and "tech" in profile.cofounder_skills.lower()
    ):
        cost = "$0-500 (infrastructure and tools only — building in-house)"
    elif profile.technical_skills.value == "intermediate":
        cost = "$500-2,000 (tools, no-code platforms, and possibly some freelance help)"
    else:
        cost = "$5,000-15,000 (freelance developers or no-code agency, depending on complexity)"

    # Success metrics
    success_metrics: list[str] = [
        "10 paying customers (or committed LOIs) within 30 days of launch",
        "Customer retention: >60% of first-month users return in month 2",
        "NPS score >40 from first 20 users",
        "At least 3 customers who would be 'very disappointed' if the product disappeared",
    ]

    if "marketplace" in text:
        success_metrics.append("Supply-side: 50+ active providers/listings within 60 days")
        success_metrics.append("Demand-side: >10% of visitors complete a transaction")

    return MVPRecommendation(
        core_hypothesis=hypothesis,
        must_have_features=must_haves,
        explicitly_out_of_scope=out_of_scope,
        suggested_timeline=timeline,
        estimated_cost=cost,
        success_metrics=success_metrics,
        wizard_of_oz_opportunities=wizard_of_oz,
    )

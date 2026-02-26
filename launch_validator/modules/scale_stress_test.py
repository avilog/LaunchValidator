"""Scale stress-testing module — What breaks at 2x, 10x, 100x?

Inspired by critical-briefs' process-brief methodology.
"""

from __future__ import annotations

from launch_validator.models import ScaleStressTest, StartupIdea, UserProfile


def _detect_characteristics(idea: StartupIdea) -> dict[str, bool]:
    """Detect product characteristics that inform scale analysis."""
    text = f"{idea.solution} {idea.revenue_model} {idea.problem}".lower()
    return {
        "is_saas": any(kw in text for kw in ["saas", "subscription", "software"]),
        "is_marketplace": any(kw in text for kw in ["marketplace", "platform", "two-sided", "matching"]),
        "has_content": any(kw in text for kw in ["content", "ugc", "user-generated", "social", "community"]),
        "needs_support": any(kw in text for kw in ["support", "service", "consulting", "onboarding"]),
        "is_physical": any(kw in text for kw in ["physical", "hardware", "delivery", "shipping", "logistics"]),
        "uses_ai": any(kw in text for kw in ["ai", "machine learning", "ml", "nlp", "prediction"]),
        "is_b2b": any(kw in text for kw in ["b2b", "enterprise", "business", "companies", "teams"]),
        "is_b2c": any(kw in text for kw in ["consumer", "b2c", "individual", "personal", "users"]),
        "handles_money": any(kw in text for kw in ["payment", "fintech", "transaction", "billing", "invoice"]),
    }


def run_stress_test(idea: StartupIdea, profile: UserProfile) -> ScaleStressTest:
    """Generate scale stress test for 2x, 10x, 100x."""
    chars = _detect_characteristics(idea)
    scale_2x: list[str] = []
    scale_10x: list[str] = []
    scale_100x: list[str] = []

    # Universal challenges
    scale_2x.extend([
        "Customer support volume doubles — can you handle it with current team?",
        "Bug reports and edge cases multiply — your technical debt becomes visible",
    ])
    scale_10x.extend([
        "Manual processes that 'work for now' become unsustainable bottlenecks",
        "Hiring becomes critical — where do you find 10x the team capacity?",
        "Your infrastructure costs jump non-linearly — have you modeled this?",
    ])
    scale_100x.extend([
        "Organizational complexity explodes — you need middle management and processes",
        "Original architecture likely needs fundamental redesign",
        "Regulatory attention increases as you become a visible market player",
    ])

    if chars["is_marketplace"]:
        scale_2x.append("Marketplace liquidity: do you have enough supply to serve 2x demand without degrading quality?")
        scale_10x.append("Trust & safety: fraud, fake listings, and disputes grow faster than legitimate activity")
        scale_10x.append("Payment processing: disputes, chargebacks, and edge cases multiply at 10x volume")
        scale_100x.append("Marketplace dynamics: power sellers dominate, small sellers leave, marketplace becomes commoditized")

    if chars["has_content"]:
        scale_2x.append("Content moderation: can you review 2x the content while maintaining quality standards?")
        scale_10x.append("Toxic content and abuse grow superlinearly — you need automated moderation at this scale")
        scale_100x.append("Content storage and CDN costs become a significant line item")

    if chars["needs_support"]:
        scale_2x.append("High-touch support doesn't scale linearly — response times degrade at 2x")
        scale_10x.append("You need self-service documentation, FAQs, and automated support to maintain quality")
        scale_100x.append("Support becomes a major cost center — need to redesign for self-service")

    if chars["is_physical"]:
        scale_2x.append("Logistics and fulfillment: can your supply chain handle 2x orders without delays?")
        scale_10x.append("Inventory management becomes critical — stockouts and overstock both kill margins")
        scale_100x.append("You need warehousing, regional distribution, and sophisticated supply chain management")

    if chars["uses_ai"]:
        scale_2x.append("AI inference costs double — are your margins still viable?")
        scale_10x.append("Model accuracy may degrade with diverse user base — need retraining and monitoring")
        scale_100x.append("AI compute costs at 100x may require custom models, on-premise deployment, or architecture changes")

    if chars["handles_money"]:
        scale_2x.append("Financial reconciliation complexity increases — manual checks become impossible")
        scale_10x.append("Fraud patterns diversify — need sophisticated fraud detection systems")
        scale_100x.append("Regulatory compliance across jurisdictions becomes a full-time department")

    if chars["is_b2b"]:
        scale_10x.append("Enterprise customers demand SLAs, SSO, audit logs, and custom integrations")
        scale_100x.append("Sales cycle complexity: you need a full sales org, not just founders doing demos")

    if chars["is_b2c"]:
        scale_10x.append("User acquisition costs typically increase at scale as you exhaust early-adopter channels")
        scale_100x.append("Consumer brand management requires PR, communications, and reputation monitoring teams")

    # Solo founder stress
    if not profile.has_cofounders:
        scale_2x.append("Solo founder: even 2x volume may exceed your personal bandwidth for support + development + sales")
        scale_10x.append("Solo founder at 10x: critical decisions get delayed, you become the single point of failure for everything")

    return ScaleStressTest(
        scale_2x=scale_2x,
        scale_10x=scale_10x,
        scale_100x=scale_100x,
    )

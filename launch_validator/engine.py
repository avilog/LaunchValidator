"""Core validation engine — orchestrates all modules and produces the final ValidationReport.

Provides two analysis modes:
- ``validate(idea, profile)`` — rule-based, deterministic, offline.
- ``validate_with_llm(idea, profile, provider)`` — LLM-powered, deep analysis.
"""

from __future__ import annotations

from launch_validator.models import (
    DimensionScore,
    Severity,
    StartupIdea,
    UserProfile,
    ValidationReport,
    Verdict,
)
from launch_validator.modules.challenger import generate_challenges
from launch_validator.modules.founder_fit import assess_founder_fit
from launch_validator.modules.market_analyzer import analyze_market
from launch_validator.modules.mvp_advisor import recommend_mvp
from launch_validator.modules.red_flag_detector import detect_red_flags
from launch_validator.modules.scale_stress_test import run_stress_test
from launch_validator.modules.unit_economics import analyze_unit_economics

# Re-export LLM engine for convenience
from launch_validator.llm_engine import validate_with_llm  # noqa: F401


# ── Dimension Scoring ────────────────────────────────────────────────────────

def _score_problem_clarity(idea: StartupIdea) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    if not idea.problem.strip():
        score = 0.0
        recs.append("Define the problem you're solving — this is the foundation of everything.")
    elif len(idea.problem) < 20:
        score = 3.0
        recs.append("Your problem statement is very brief. Elaborate: who feels this pain, how often, and how severely?")
    else:
        score = 6.0
        if idea.customer_validation.strip():
            score += 2.0
        else:
            recs.append("Add customer validation evidence: quotes, surveys, interviews, or waitlist signups.")
        if idea.target_customer.strip() and len(idea.target_customer) > 10:
            score += 1.0
        else:
            recs.append("Make your target customer more specific: job title, company size, industry.")

    return DimensionScore(
        name="Problem Clarity",
        score=min(score, 10),
        weight=0.20,
        reasoning="How well-defined, validated, and painful is the problem you're solving?",
        recommendations=recs,
    )


def _score_solution_fit(idea: StartupIdea) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    if not idea.solution.strip():
        score = 0.0
        recs.append("Describe your proposed solution.")
    else:
        score = 5.0
        if idea.unique_value_proposition.strip():
            score += 2.0
        else:
            recs.append("Articulate your unique value proposition: why is your solution 10x better than alternatives?")
        if idea.unfair_advantage.strip():
            score += 1.5
        else:
            recs.append("Identify your unfair advantage: proprietary data, network, expertise, or technology.")
        if idea.existing_alternatives.strip():
            score += 1.0
        else:
            recs.append("Research existing alternatives — understanding competition validates the market.")

    return DimensionScore(
        name="Solution Fit",
        score=min(score, 10),
        weight=0.15,
        reasoning="How well does your solution address the problem, and is it differentiated?",
        recommendations=recs,
    )


def _score_market_opportunity(idea: StartupIdea) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    if idea.market_size_estimate.strip():
        score += 2.0
    else:
        recs.append("Estimate your market size (TAM/SAM/SOM) using industry reports or bottom-up calculation.")

    if idea.target_customer.strip():
        vague = ["everyone", "all people", "anyone", "anybody", "users"]
        if any(v in idea.target_customer.lower() for v in vague):
            score -= 2.0
            recs.append("'Everyone' is not a target customer. Narrow down to a specific, reachable segment.")
        else:
            score += 1.5
    else:
        score -= 2.0
        recs.append("Define your target customer segment.")

    if idea.customer_validation.strip():
        score += 1.5
    else:
        recs.append("Validate demand: talk to 10+ potential customers, run a landing page test, or collect LOIs.")

    return DimensionScore(
        name="Market Opportunity",
        score=min(max(score, 0), 10),
        weight=0.20,
        reasoning="Is the market large enough, growing, and accessible to you?",
        recommendations=recs,
    )


def _score_business_model(idea: StartupIdea) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    if not idea.revenue_model.strip():
        score = 1.0
        recs.append("CRITICAL: Define how you'll make money. No revenue model = no business.")
    else:
        score = 6.0
        # Check for specificity
        vague_models = ["ads", "advertising", "figure out later", "tbd"]
        if any(v in idea.revenue_model.lower() for v in vague_models):
            score -= 2.0
            recs.append("Your revenue model is vague or relies on ads (extremely hard for startups). Be more specific.")
        # Bonus for pricing detail
        if any(c.isdigit() for c in idea.revenue_model):
            score += 2.0  # has numbers = some pricing thought
        else:
            recs.append("Add specific pricing to your revenue model (e.g., '$29/month per seat').")

    return DimensionScore(
        name="Business Model",
        score=min(max(score, 0), 10),
        weight=0.20,
        reasoning="Is there a clear, viable path to revenue?",
        recommendations=recs,
    )


def _score_competitive_position(idea: StartupIdea) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    if not idea.existing_alternatives.strip():
        score = 3.0
        recs.append("Research your competition. 'No competitors' usually means no market or insufficient research.")
    else:
        score = 6.0
        no_comp = ["no competition", "no competitor", "none", "nothing"]
        if any(nc in idea.existing_alternatives.lower() for nc in no_comp):
            score = 2.0
            recs.append("Claiming zero competition is a major red flag. Every problem has alternatives, even doing nothing.")
        else:
            score = 7.0

    if idea.unique_value_proposition.strip():
        score += 1.0
    else:
        recs.append("Define your unique value proposition: what makes you different AND better?")

    if idea.unfair_advantage.strip():
        score += 1.0
    else:
        recs.append("What's your moat? Network effects, proprietary data, brand, switching costs, patents?")

    return DimensionScore(
        name="Competitive Position",
        score=min(max(score, 0), 10),
        weight=0.15,
        reasoning="How defensible is your position against existing and future competitors?",
        recommendations=recs,
    )


def _score_execution_readiness(idea: StartupIdea, profile: UserProfile) -> DimensionScore:
    score = 5.0
    recs: list[str] = []

    from launch_validator.modules.founder_fit import EXP_SCORES

    # Technical readiness
    tech = EXP_SCORES[profile.technical_skills]
    biz = EXP_SCORES[profile.business_skills]
    avg_skills = (tech + biz) / 2
    score = avg_skills * 0.5 + 2.5  # base from skills

    # Team
    if profile.has_cofounders:
        score += 1.5
    else:
        recs.append("Consider finding a co-founder with complementary skills.")

    # Resources
    if profile.available_budget >= 10000:
        score += 1.0
    elif profile.available_budget <= 0:
        score -= 1.0
        recs.append("Secure some initial capital — even $5K enables essential tools and services.")

    # Time
    if profile.time_commitment.value in ("full_time", "all_in"):
        score += 1.0
    else:
        recs.append("Part-time commitment may not be enough — plan a transition to full-time if the idea validates.")

    # Runway
    if profile.runway_months >= 12:
        score += 0.5
    elif 0 < profile.runway_months < 6:
        score -= 1.5
        recs.append(f"Only {profile.runway_months} months of runway. Extend it before committing fully.")

    return DimensionScore(
        name="Execution Readiness",
        score=min(max(score, 0), 10),
        weight=0.10,
        reasoning="Does your team have the skills, resources, and commitment to execute?",
        recommendations=recs,
    )


# ── Main Engine ──────────────────────────────────────────────────────────────

def _compute_overall_score(dimensions: list[DimensionScore], red_flags: list) -> float:
    """Weighted average of dimension scores, penalized by red flags."""
    if not dimensions:
        return 0.0

    total_weight = sum(d.weight for d in dimensions)
    if total_weight == 0:
        return 0.0

    weighted_sum = sum(d.score * d.weight for d in dimensions)
    base_score = (weighted_sum / total_weight) * 10  # scale to 0-100

    # Red flag penalties
    fatal_count = sum(1 for f in red_flags if f.severity == Severity.FATAL)
    serious_count = sum(1 for f in red_flags if f.severity == Severity.SERIOUS)
    caution_count = sum(1 for f in red_flags if f.severity == Severity.CAUTION)

    penalty = fatal_count * 15 + serious_count * 5 + caution_count * 2
    return max(round(base_score - penalty, 1), 0)


def _determine_verdict(score: float, red_flags: list) -> tuple[Verdict, str]:
    """Determine go/no-go verdict from score and flags."""
    fatal_count = sum(1 for f in red_flags if f.severity == Severity.FATAL)

    if fatal_count >= 2 or score < 25:
        return Verdict.NO_GO, (
            "This idea has fundamental issues that need to be resolved before investing "
            "significant time or money. Address the fatal red flags first."
        )
    if fatal_count == 1 or score < 40:
        return Verdict.RISKY, (
            "This idea has significant risks that could derail it. Resolve the critical "
            "issues before committing. Consider pivoting if the core assumptions don't hold."
        )
    if score < 65:
        return Verdict.CONDITIONAL_GO, (
            "This idea has potential but needs work. Address the serious gaps identified, "
            "validate key assumptions, and proceed with a lean MVP approach."
        )
    return Verdict.GO, (
        "This idea shows strong fundamentals. Move forward with a focused MVP, but "
        "stay vigilant on the identified risks. Validate early and iterate fast."
    )


def _extract_strengths_and_challenges(
    dimensions: list[DimensionScore],
    red_flags: list,
    founder_fit,
) -> tuple[list[str], list[str], list[str]]:
    """Pull out key strengths, challenges, and next steps."""
    strengths: list[str] = []
    challenges: list[str] = []
    next_steps: list[str] = []

    # From dimensions
    for d in sorted(dimensions, key=lambda x: x.score, reverse=True):
        if d.score >= 7:
            strengths.append(f"{d.name}: strong ({d.score}/10)")
        elif d.score <= 4:
            challenges.append(f"{d.name}: needs significant work ({d.score}/10)")

    # From founder fit
    strengths.extend(founder_fit.strengths[:3])
    challenges.extend(founder_fit.gaps[:3])

    # From red flags → next steps
    for flag in red_flags[:5]:
        if flag.mitigation:
            next_steps.append(f"[{flag.severity.value.upper()}] {flag.mitigation}")

    # From dimension recommendations → next steps
    for d in dimensions:
        for rec in d.recommendations[:2]:
            next_steps.append(rec)

    # Deduplicate
    next_steps = list(dict.fromkeys(next_steps))[:10]
    strengths = list(dict.fromkeys(strengths))[:8]
    challenges = list(dict.fromkeys(challenges))[:8]

    return strengths, challenges, next_steps


def validate(idea: StartupIdea, profile: UserProfile) -> ValidationReport:
    """Run full validation pipeline and produce a comprehensive report."""

    # 1. Score dimensions
    dimensions = [
        _score_problem_clarity(idea),
        _score_solution_fit(idea),
        _score_market_opportunity(idea),
        _score_business_model(idea),
        _score_competitive_position(idea),
        _score_execution_readiness(idea, profile),
    ]

    # 2. Detect red flags
    red_flags = detect_red_flags(idea, profile)

    # 3. Generate challenge questions
    challenges = generate_challenges(idea, profile)

    # 4. Market analysis
    market = analyze_market(idea)

    # 5. Founder fit
    fit = assess_founder_fit(idea, profile)

    # 6. Scale stress test
    stress = run_stress_test(idea, profile)

    # 7. Unit economics
    economics = analyze_unit_economics(idea, profile)

    # 8. MVP recommendation
    mvp = recommend_mvp(idea, profile)

    # 9. Compute overall score & verdict
    overall_score = _compute_overall_score(dimensions, red_flags)
    verdict, verdict_summary = _determine_verdict(overall_score, red_flags)

    # 10. Extract key insights
    strengths, challenges_list, next_steps = _extract_strengths_and_challenges(
        dimensions, red_flags, fit
    )

    return ValidationReport(
        idea=idea,
        profile=profile,
        overall_score=overall_score,
        verdict=verdict,
        verdict_summary=verdict_summary,
        dimension_scores=dimensions,
        red_flags=red_flags,
        challenge_questions=challenges,
        market_analysis=market,
        founder_fit=fit,
        scale_stress_test=stress,
        unit_economics=economics,
        mvp_recommendation=mvp,
        strengths=strengths,
        critical_challenges=challenges_list,
        next_steps=next_steps,
    )

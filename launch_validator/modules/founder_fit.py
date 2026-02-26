"""Founder-Idea fit assessment — evaluates whether the founder's profile matches the idea's demands."""

from __future__ import annotations

from launch_validator.models import (
    ExperienceLevel,
    FounderFitAssessment,
    StartupIdea,
    TimeCommitment,
    UserProfile,
)


EXP_SCORES = {
    ExperienceLevel.NONE: 0,
    ExperienceLevel.BEGINNER: 2,
    ExperienceLevel.INTERMEDIATE: 5,
    ExperienceLevel.ADVANCED: 7,
    ExperienceLevel.EXPERT: 10,
}


def _assess_technical_fit(idea: StartupIdea, profile: UserProfile) -> tuple[float, list[str], list[str]]:
    """Score technical readiness."""
    strengths: list[str] = []
    gaps: list[str] = []
    tech_score = EXP_SCORES[profile.technical_skills]

    text = idea.solution.lower()
    high_tech = any(kw in text for kw in ["ai", "machine learning", "blockchain", "ml", "deep learning", "neural"])
    medium_tech = any(kw in text for kw in ["app", "platform", "saas", "api", "software", "web", "mobile"])

    if high_tech:
        if tech_score >= 7:
            strengths.append("Strong technical skills aligned with complex tech product")
        elif tech_score >= 5:
            gaps.append("Intermediate technical skills may be insufficient for AI/ML/blockchain product")
            tech_score = max(tech_score - 2, 0)
        else:
            gaps.append("Critical: Building advanced tech product without advanced technical skills")
            tech_score = max(tech_score - 4, 0)
    elif medium_tech:
        if tech_score >= 5:
            strengths.append("Technical skills adequate for software product development")
        elif tech_score >= 2:
            gaps.append("Basic technical skills — consider no-code tools or a technical co-founder")
        else:
            gaps.append("No technical skills for a software product — need co-founder or outsourcing")
    else:
        if tech_score >= 5:
            strengths.append("Technical skills exceed what the idea requires — execution advantage")

    # Co-founder compensation
    if profile.has_cofounders and "tech" in profile.cofounder_skills.lower():
        if tech_score < 5:
            strengths.append("Technical co-founder compensates for your technical gaps")
            tech_score = min(tech_score + 3, 8)

    return tech_score, strengths, gaps


def _assess_domain_fit(idea: StartupIdea, profile: UserProfile) -> tuple[float, list[str], list[str]]:
    """Score domain expertise relevance."""
    strengths: list[str] = []
    gaps: list[str] = []
    domain_score = 5.0  # neutral default

    if profile.domain_experience.strip():
        idea_text = f"{idea.problem} {idea.solution} {idea.target_customer}".lower()
        domain_words = profile.domain_experience.lower().split()
        overlap = sum(1 for w in domain_words if len(w) > 3 and w in idea_text)
        if overlap >= 2:
            domain_score = 8.0
            strengths.append(f"Domain experience in '{profile.domain_experience}' aligns well with this idea")
        elif overlap >= 1:
            domain_score = 6.0
            strengths.append(f"Some domain overlap from '{profile.domain_experience}'")
        else:
            domain_score = 3.0
            gaps.append(f"Your domain experience ('{profile.domain_experience}') doesn't clearly overlap with this idea's space")
    else:
        domain_score = 2.0
        gaps.append("No stated domain expertise — you'll need to learn the industry from scratch")

    if profile.years_of_experience >= 10:
        strengths.append(f"{profile.years_of_experience} years of professional experience adds general business maturity")
        domain_score = min(domain_score + 1, 10)
    elif profile.years_of_experience < 3:
        gaps.append("Limited professional experience may slow early business development")

    return domain_score, strengths, gaps


def _assess_resource_fit(idea: StartupIdea, profile: UserProfile) -> tuple[float, list[str], list[str], list[str]]:
    """Score resource readiness (time, money, team)."""
    strengths: list[str] = []
    gaps: list[str] = []
    risks: list[str] = []
    resource_score = 5.0

    # Time commitment
    if profile.time_commitment == TimeCommitment.ALL_IN:
        resource_score += 2
        strengths.append("Full-time+ commitment maximizes speed and focus")
    elif profile.time_commitment == TimeCommitment.FULL_TIME:
        resource_score += 1.5
        strengths.append("Full-time dedication to the startup")
    elif profile.time_commitment == TimeCommitment.PART_TIME:
        gaps.append("Part-time commitment slows progress — competitors working full-time will outpace you")
        risks.append("Part-time execution risk: key decisions delayed, momentum lost")
    else:
        gaps.append("Side-project time investment is rarely enough to reach product-market fit")
        risks.append("High risk of abandonment when side-project progress feels too slow")
        resource_score -= 1

    # Budget
    if profile.available_budget >= 50000:
        strengths.append(f"Budget of ${profile.available_budget:,.0f} provides meaningful runway for development and marketing")
        resource_score += 1
    elif profile.available_budget >= 10000:
        strengths.append(f"Budget of ${profile.available_budget:,.0f} is sufficient for lean MVP development")
    elif profile.available_budget > 0:
        gaps.append(f"Budget of ${profile.available_budget:,.0f} is very tight — prioritize ruthlessly")
    else:
        gaps.append("Zero budget — you'll need to bootstrap entirely with sweat equity")
        resource_score -= 1

    # Runway
    if profile.runway_months >= 18:
        strengths.append(f"{profile.runway_months} months of runway — strong position for iterating to PMF")
    elif profile.runway_months >= 12:
        strengths.append(f"{profile.runway_months} months of runway — adequate but move fast")
    elif profile.runway_months >= 6:
        risks.append(f"Only {profile.runway_months} months of runway — tight timeline to show traction")
    elif profile.runway_months > 0:
        risks.append(f"Only {profile.runway_months} months of runway — dangerously short")
        resource_score -= 2

    # Team
    if profile.has_cofounders:
        strengths.append("Co-founder team reduces single-point-of-failure risk")
        resource_score += 1
    else:
        risks.append("Solo founder risk: burnout, blind spots, slower execution")

    return min(max(resource_score, 0), 10), strengths, gaps, risks


def assess_founder_fit(idea: StartupIdea, profile: UserProfile) -> FounderFitAssessment:
    """Full founder-idea fit assessment."""
    all_strengths: list[str] = []
    all_gaps: list[str] = []
    all_risks: list[str] = []
    all_recs: list[str] = []

    tech_score, s, g = _assess_technical_fit(idea, profile)
    all_strengths.extend(s)
    all_gaps.extend(g)

    domain_score, s, g = _assess_domain_fit(idea, profile)
    all_strengths.extend(s)
    all_gaps.extend(g)

    resource_score, s, g, r = _assess_resource_fit(idea, profile)
    all_strengths.extend(s)
    all_gaps.extend(g)
    all_risks.extend(r)

    # Business skills
    biz_score = EXP_SCORES[profile.business_skills]
    if biz_score >= 7:
        all_strengths.append("Strong business skills for go-to-market and fundraising")
    elif biz_score <= 3:
        all_gaps.append("Limited business skills — consider a business-focused advisor or co-founder")

    # Ambition alignment
    if profile.ambitions.strip():
        all_recs.append(f"Your stated ambition: '{profile.ambitions}' — validate that this idea is the best vehicle for that goal")

    # Generate recommendations from gaps
    if any("technical" in g.lower() for g in all_gaps):
        all_recs.append("Prioritize finding a technical co-founder or learning no-code tools (Bubble, Webflow, Airtable)")
    if any("domain" in g.lower() for g in all_gaps):
        all_recs.append("Immerse yourself in the target domain: join communities, read industry reports, shadow potential customers")
    if any("budget" in g.lower() or "runway" in g.lower() for g in all_gaps):
        all_recs.append("Extend your financial runway before going all-in: consulting, grants, pre-sales, or angel investment")
    if any("part-time" in g.lower() or "side-project" in g.lower() for g in all_gaps):
        all_recs.append("Set a clear 'go full-time' trigger: e.g., '10 paying customers' or '$2K MRR'")

    # Overall fit score (weighted average)
    overall = (
        tech_score * 0.25
        + domain_score * 0.25
        + resource_score * 0.25
        + biz_score * 0.25
    )

    return FounderFitAssessment(
        overall_fit_score=round(overall, 1),
        strengths=all_strengths,
        gaps=all_gaps,
        recommendations=all_recs,
        risk_factors=all_risks,
    )

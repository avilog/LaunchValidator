"""LLM-powered validation engine — uses an LLM provider to produce the full report."""

from __future__ import annotations

import json
import re

from launch_validator.llm.base import LLMProvider
from launch_validator.llm.prompt import SYSTEM_PROMPT, build_user_prompt
from launch_validator.models import (
    ChallengeQuestion,
    DimensionScore,
    FounderFitAssessment,
    MarketAnalysis,
    MVPRecommendation,
    RedFlag,
    Reference,
    ScaleStressTest,
    Severity,
    StartupIdea,
    UnitEconomics,
    UserProfile,
    ValidationReport,
    Verdict,
)


def _extract_json(text: str) -> dict:
    """Extract JSON from an LLM response, handling markdown fences."""
    # Try direct parse first
    text = text.strip()
    if text.startswith("{"):
        return json.loads(text)

    # Try to extract from markdown code fences
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1).strip())

    # Last resort: find the first { and last }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start : end + 1])

    raise ValueError("Could not extract valid JSON from LLM response")


_SEVERITY_MAP = {"fatal": Severity.FATAL, "serious": Severity.SERIOUS, "caution": Severity.CAUTION}
_VERDICT_MAP = {
    "go": Verdict.GO,
    "conditional_go": Verdict.CONDITIONAL_GO,
    "risky": Verdict.RISKY,
    "no_go": Verdict.NO_GO,
}


def _parse_report(data: dict, idea: StartupIdea, profile: UserProfile) -> ValidationReport:
    """Parse the LLM JSON response into a ValidationReport."""
    dimensions = [
        DimensionScore(
            name=d["name"],
            score=min(max(float(d["score"]), 0), 10),
            weight=float(d["weight"]),
            reasoning=d.get("reasoning", ""),
            recommendations=d.get("recommendations", []),
        )
        for d in data.get("dimension_scores", [])
    ]

    red_flags = [
        RedFlag(
            severity=_SEVERITY_MAP.get(f["severity"], Severity.CAUTION),
            category=f.get("category", ""),
            title=f["title"],
            description=f["description"],
            mitigation=f.get("mitigation", ""),
        )
        for f in data.get("red_flags", [])
    ]

    challenges = [
        ChallengeQuestion(
            category=q.get("category", ""),
            question=q["question"],
            why_it_matters=q.get("why_it_matters", ""),
            risk_if_unanswered=q.get("risk_if_unanswered", ""),
        )
        for q in data.get("challenge_questions", [])
    ]

    market_data = data.get("market_analysis", {})
    market = MarketAnalysis(
        tam_description=market_data.get("tam_description", ""),
        sam_description=market_data.get("sam_description", ""),
        som_description=market_data.get("som_description", ""),
        growth_signals=market_data.get("growth_signals", []),
        headwinds=market_data.get("headwinds", []),
    )

    fit_data = data.get("founder_fit", {})
    founder_fit = FounderFitAssessment(
        overall_fit_score=min(max(float(fit_data.get("overall_fit_score", 5)), 0), 10),
        strengths=fit_data.get("strengths", []),
        gaps=fit_data.get("gaps", []),
        recommendations=fit_data.get("recommendations", []),
        risk_factors=fit_data.get("risk_factors", []),
    )

    stress_data = data.get("scale_stress_test", {})
    stress = ScaleStressTest(
        scale_2x=stress_data.get("scale_2x", []),
        scale_10x=stress_data.get("scale_10x", []),
        scale_100x=stress_data.get("scale_100x", []),
    )

    econ_data = data.get("unit_economics", {})
    economics = UnitEconomics(
        estimated_cac=econ_data.get("estimated_cac", ""),
        estimated_ltv=econ_data.get("estimated_ltv", ""),
        ltv_cac_ratio=econ_data.get("ltv_cac_ratio", ""),
        gross_margin_estimate=econ_data.get("gross_margin_estimate", ""),
        breakeven_analysis=econ_data.get("breakeven_analysis", ""),
        verdict=econ_data.get("verdict", ""),
    )

    mvp_data = data.get("mvp_recommendation", {})
    mvp = MVPRecommendation(
        core_hypothesis=mvp_data.get("core_hypothesis", ""),
        must_have_features=mvp_data.get("must_have_features", []),
        explicitly_out_of_scope=mvp_data.get("explicitly_out_of_scope", []),
        suggested_timeline=mvp_data.get("suggested_timeline", ""),
        estimated_cost=mvp_data.get("estimated_cost", ""),
        success_metrics=mvp_data.get("success_metrics", []),
        wizard_of_oz_opportunities=mvp_data.get("wizard_of_oz_opportunities", []),
    )

    references = [
        Reference(
            id=int(r.get("id", i + 1)),
            source=r.get("source", ""),
            url=r.get("url", ""),
            detail=r.get("detail", ""),
        )
        for i, r in enumerate(data.get("references", []))
    ]

    overall_score = min(max(float(data.get("overall_score", 0)), 0), 100)
    verdict = _VERDICT_MAP.get(data.get("verdict", "risky"), Verdict.RISKY)
    verdict_summary = data.get("verdict_summary", "")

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
        founder_fit=founder_fit,
        scale_stress_test=stress,
        unit_economics=economics,
        mvp_recommendation=mvp,
        strengths=data.get("strengths", []),
        critical_challenges=data.get("critical_challenges", []),
        next_steps=data.get("next_steps", []),
        references=references,
    )


def validate_with_llm(
    idea: StartupIdea,
    profile: UserProfile,
    provider: LLMProvider,
) -> ValidationReport:
    """Run the full validation pipeline using an LLM provider.

    Args:
        idea: The startup idea to validate.
        profile: The founder's profile.
        provider: An initialized LLM provider instance.

    Returns:
        A ValidationReport populated by the LLM's analysis.
    """
    user_prompt = build_user_prompt(idea, profile)
    raw_response = provider.complete(SYSTEM_PROMPT, user_prompt)
    data = _extract_json(raw_response)
    return _parse_report(data, idea, profile)

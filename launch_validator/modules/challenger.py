"""Devil's Advocate module — generates targeted challenge questions based on idea + profile."""

from __future__ import annotations

from launch_validator.data.challenge_questions import CHALLENGE_QUESTIONS
from launch_validator.models import ChallengeQuestion, StartupIdea, UserProfile


def _personalize_question(q: str, idea: StartupIdea) -> str:
    """Fill in template placeholders from the idea data."""
    return (
        q.replace("{target_customer}", idea.target_customer or "your target customer")
         .replace("{solution}", idea.solution or "your solution")
         .replace("{problem}", idea.problem or "your problem")
         .replace("{revenue_model}", idea.revenue_model or "your revenue model")
    )


def _relevance_score(category: str, idea: StartupIdea, profile: UserProfile) -> float:
    """Higher score = more relevant to include for this particular idea + profile."""
    score = 1.0

    if category == "problem_validation":
        if not idea.customer_validation.strip():
            score += 2.0  # no validation yet — ask hard questions
        if not idea.problem.strip():
            score += 1.0

    elif category == "customer_clarity":
        vague_terms = ["everyone", "people", "users", "businesses", "companies"]
        if any(t in idea.target_customer.lower() for t in vague_terms):
            score += 2.0
        if not idea.target_customer.strip():
            score += 1.5

    elif category == "solution_fit":
        if idea.stage == "idea":
            score += 1.5  # pre-build stage: challenge the solution
        if not idea.existing_alternatives.strip():
            score += 1.0

    elif category == "business_model":
        if not idea.revenue_model.strip():
            score += 2.0
        if "free" in idea.revenue_model.lower():
            score += 1.0

    elif category == "competition":
        no_comp_signals = ["no competition", "no competitor", "unique", "first"]
        if any(s in idea.existing_alternatives.lower() for s in no_comp_signals):
            score += 2.0
        if not idea.existing_alternatives.strip():
            score += 1.5

    elif category == "execution_risk":
        if profile.time_commitment.value in ("side_project", "part_time"):
            score += 1.0
        if profile.runway_months > 0 and profile.runway_months < 12:
            score += 1.0

    elif category == "founder_fit":
        if profile.technical_skills.value in ("none", "beginner"):
            score += 1.0
        if not profile.has_cofounders:
            score += 0.5
        if profile.years_of_experience < 2:
            score += 1.0

    return score


def generate_challenges(
    idea: StartupIdea,
    profile: UserProfile,
    max_questions: int = 15,
) -> list[ChallengeQuestion]:
    """Select and personalize the most relevant challenge questions."""
    scored_questions: list[tuple[float, str, dict]] = []

    for category, questions in CHALLENGE_QUESTIONS.items():
        relevance = _relevance_score(category, idea, profile)
        for q_data in questions:
            scored_questions.append((relevance, category, q_data))

    # Sort by relevance descending, take top N
    scored_questions.sort(key=lambda x: x[0], reverse=True)

    results: list[ChallengeQuestion] = []
    for _, category, q_data in scored_questions[:max_questions]:
        results.append(ChallengeQuestion(
            category=category,
            question=_personalize_question(q_data["question"], idea),
            why_it_matters=q_data["why_it_matters"],
            risk_if_unanswered=q_data["risk_if_unanswered"],
        ))

    return results

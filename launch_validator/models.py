"""Data models for LaunchValidator."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ── Enums ────────────────────────────────────────────────────────────────────

class ExperienceLevel(Enum):
    NONE = "none"
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class RiskTolerance(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TimeCommitment(Enum):
    SIDE_PROJECT = "side_project"       # <10 hrs/week
    PART_TIME = "part_time"             # 10-30 hrs/week
    FULL_TIME = "full_time"             # 30-50 hrs/week
    ALL_IN = "all_in"                   # 50+ hrs/week


class Severity(Enum):
    FATAL = "fatal"
    SERIOUS = "serious"
    CAUTION = "caution"


class Verdict(Enum):
    GO = "go"
    CONDITIONAL_GO = "conditional_go"
    RISKY = "risky"
    NO_GO = "no_go"


# ── User Profile ─────────────────────────────────────────────────────────────

@dataclass
class CofounderProfile:
    """Lightweight profile for a co-founder."""
    name: str = ""
    technical_skills: ExperienceLevel = ExperienceLevel.NONE
    business_skills: ExperienceLevel = ExperienceLevel.NONE
    domain_experience: str = ""
    years_of_experience: int = 0
    role: str = ""                                # e.g. "CTO", "COO"
    linkedin_url: str = ""


@dataclass
class UserProfile:
    name: str = ""
    technical_skills: ExperienceLevel = ExperienceLevel.NONE
    business_skills: ExperienceLevel = ExperienceLevel.NONE
    domain_experience: str = ""                   # free-text industry/domain
    years_of_experience: int = 0
    available_budget: float = 0.0                 # USD
    time_commitment: TimeCommitment = TimeCommitment.SIDE_PROJECT
    risk_tolerance: RiskTolerance = RiskTolerance.MEDIUM
    has_cofounders: bool = False
    cofounder_skills: str = ""
    cofounders: list[CofounderProfile] = field(default_factory=list)
    ambitions: str = ""                           # what they want to achieve
    runway_months: int = 0                        # how long they can sustain
    network_strength: str = ""                    # description of network/contacts


# ── Startup Idea ─────────────────────────────────────────────────────────────

@dataclass
class StartupIdea:
    name: str = ""
    one_liner: str = ""
    problem: str = ""
    target_customer: str = ""
    solution: str = ""
    revenue_model: str = ""
    unique_value_proposition: str = ""
    existing_alternatives: str = ""
    unfair_advantage: str = ""
    stage: str = "idea"                           # idea / mvp / launched
    market_size_estimate: str = ""
    customer_validation: str = ""                 # any evidence of demand


# ── Scoring & Analysis Results ───────────────────────────────────────────────

@dataclass
class DimensionScore:
    name: str
    score: float               # 0-10
    weight: float              # relative weight 0-1
    reasoning: str = ""
    recommendations: list[str] = field(default_factory=list)


@dataclass
class RedFlag:
    severity: Severity
    category: str              # market / product / team / financial / execution
    title: str
    description: str
    mitigation: str = ""


@dataclass
class ChallengeQuestion:
    category: str
    question: str
    why_it_matters: str
    risk_if_unanswered: str


@dataclass
class CompetitorInsight:
    name: str
    description: str
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    differentiation_gap: str = ""


@dataclass
class MarketAnalysis:
    tam_description: str = ""
    sam_description: str = ""
    som_description: str = ""
    growth_signals: list[str] = field(default_factory=list)
    headwinds: list[str] = field(default_factory=list)
    competitors: list[CompetitorInsight] = field(default_factory=list)


@dataclass
class FounderFitAssessment:
    overall_fit_score: float = 0.0       # 0-10
    strengths: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    risk_factors: list[str] = field(default_factory=list)


@dataclass
class ScaleStressTest:
    """What breaks at 2x, 10x, 100x?"""
    scale_2x: list[str] = field(default_factory=list)
    scale_10x: list[str] = field(default_factory=list)
    scale_100x: list[str] = field(default_factory=list)


@dataclass
class UnitEconomics:
    estimated_cac: str = ""
    estimated_ltv: str = ""
    ltv_cac_ratio: str = ""
    gross_margin_estimate: str = ""
    breakeven_analysis: str = ""
    verdict: str = ""


@dataclass
class MVPRecommendation:
    core_hypothesis: str = ""
    must_have_features: list[str] = field(default_factory=list)
    explicitly_out_of_scope: list[str] = field(default_factory=list)
    suggested_timeline: str = ""
    estimated_cost: str = ""
    success_metrics: list[str] = field(default_factory=list)
    wizard_of_oz_opportunities: list[str] = field(default_factory=list)


@dataclass
class Reference:
    """A verifiable source backing a factual claim in the report."""
    id: int                    # citation number [1], [2], ...
    source: str                # e.g. "Grand View Research", "Statista"
    url: str = ""              # URL for the reader to verify
    detail: str = ""           # what the reference supports


# ── Final Report ─────────────────────────────────────────────────────────────

@dataclass
class ValidationReport:
    idea: StartupIdea = field(default_factory=StartupIdea)
    profile: UserProfile = field(default_factory=UserProfile)
    overall_score: float = 0.0                  # 0-100
    verdict: Verdict = Verdict.RISKY
    verdict_summary: str = ""
    dimension_scores: list[DimensionScore] = field(default_factory=list)
    red_flags: list[RedFlag] = field(default_factory=list)
    challenge_questions: list[ChallengeQuestion] = field(default_factory=list)
    market_analysis: MarketAnalysis = field(default_factory=MarketAnalysis)
    founder_fit: FounderFitAssessment = field(default_factory=FounderFitAssessment)
    scale_stress_test: ScaleStressTest = field(default_factory=ScaleStressTest)
    unit_economics: UnitEconomics = field(default_factory=UnitEconomics)
    mvp_recommendation: MVPRecommendation = field(default_factory=MVPRecommendation)
    strengths: list[str] = field(default_factory=list)
    critical_challenges: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    references: list[Reference] = field(default_factory=list)

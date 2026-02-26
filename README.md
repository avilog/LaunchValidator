# LaunchValidator

**Comprehensive startup idea validator that challenges assumptions, stress-tests viability, and gives you an honest assessment — not cheerleading.**

> *"Finding problems early is a gift."*

LaunchValidator acts like a skeptical mentor who has seen hundreds of startups fail. It challenges your idea, exposes blind spots, and forces you to think clearly about reality before committing time and money.

## What It Does

Given your **founder profile** (skills, experience, resources, ambitions) and your **startup idea**, LaunchValidator produces a comprehensive validation report that includes:

| Section | What You Get |
|---------|-------------|
| **Overall Score & Verdict** | 0-100 viability score with GO / CONDITIONAL GO / RISKY / NO-GO verdict |
| **6-Dimension Scoring** | Problem Clarity, Solution Fit, Market Opportunity, Business Model, Competitive Position, Execution Readiness |
| **Red Flag Detection** | Pattern-matched against 24+ known startup failure patterns (fatal / serious / caution) |
| **Devil's Advocate Questions** | 15 targeted challenge questions personalized to YOUR idea's weaknesses |
| **Market Analysis** | TAM/SAM/SOM guidance, growth signals, headwinds, competitive landscape |
| **Founder-Idea Fit** | Assessment of whether YOUR skills, resources, and experience match THIS idea's demands |
| **Scale Stress Test** | What breaks at 2x, 10x, and 100x scale? |
| **Unit Economics** | CAC, LTV, margins, and break-even analysis tailored to your revenue model |
| **MVP Recommendation** | Ruthlessly scoped MVP with Wizard-of-Oz opportunities, timeline, cost, and success metrics |
| **Prioritized Next Steps** | Concrete, actionable steps to validate or kill the idea |

## Quick Start

### Install

```bash
pip install rich pydantic
```

### Interactive Mode (Recommended)

```bash
python -m launch_validator.cli
```

The CLI walks you through a guided interview collecting your profile and idea details, then generates the full report.

### Programmatic Usage

```python
from launch_validator.engine import validate
from launch_validator.models import (
    ExperienceLevel, RiskTolerance, StartupIdea,
    TimeCommitment, UserProfile,
)
from launch_validator.report import print_report, save_report

profile = UserProfile(
    name="Your Name",
    technical_skills=ExperienceLevel.INTERMEDIATE,
    business_skills=ExperienceLevel.BEGINNER,
    domain_experience="your industry",
    years_of_experience=5,
    available_budget=10000,
    time_commitment=TimeCommitment.FULL_TIME,
    risk_tolerance=RiskTolerance.MEDIUM,
    has_cofounders=False,
    ambitions="Build a profitable SaaS",
    runway_months=12,
)

idea = StartupIdea(
    name="MyStartup",
    one_liner="One sentence description",
    problem="The specific problem you solve",
    target_customer="Who has this problem",
    solution="How you solve it",
    revenue_model="How you make money",
    existing_alternatives="Current competitors/workarounds",
)

report = validate(idea, profile)
print_report(report)              # Rich terminal output
path = save_report(report)        # Save as Markdown
```

### Run the Demo

```bash
PYTHONPATH=. python examples/demo.py
```

## How Scoring Works

### Dimensions (weighted, 0-10 each)

- **Problem Clarity (20%)** — Is the problem real, validated, and painful?
- **Market Opportunity (20%)** — Is the market large, growing, and reachable?
- **Business Model (20%)** — Is there a clear, viable path to revenue?
- **Solution Fit (15%)** — Is the solution differentiated and compelling?
- **Competitive Position (15%)** — How defensible are you against competitors?
- **Execution Readiness (10%)** — Does your team have the skills and resources?

### Red Flag Penalties

- **Fatal** flags: -15 points each
- **Serious** flags: -5 points each
- **Caution** flags: -2 points each

### Verdict Thresholds

| Score | Verdict |
|-------|---------|
| 65+ | **GO** — Strong fundamentals, proceed with MVP |
| 40-64 | **CONDITIONAL GO** — Potential exists, address gaps |
| 25-39 | **RISKY** — Significant issues, consider pivoting |
| <25 | **NO-GO** — Fundamental problems, rethink entirely |

## Red Flags Detected

The system scans for 24+ known startup failure patterns including:

**Fatal:** No competition claimed, monetization deferred, viral growth as strategy, solution looking for a problem, fatal platform dependency, targeting "everyone"

**Serious:** Clone without differentiation, "build it and they will come", unrealistic timelines, solo founder in complex space, zero customer validation, massive behavior change required

**Caution:** Crowded market, regulatory complexity, two-sided marketplace, no technical capability

## Output

Reports are saved as Markdown to `.ideas/<idea-name>/validation.md` and can also be viewed in the terminal with Rich formatting.

## Architecture

```
launch_validator/
├── cli.py                    # Interactive terminal interface
├── engine.py                 # Core validation orchestrator
├── models.py                 # Data models (Profile, Idea, Report)
├── report.py                 # Rich terminal + Markdown report generation
├── data/
│   ├── red_flags.py          # 24+ failure pattern definitions
│   └── challenge_questions.py # Devil's advocate question library
└── modules/
    ├── red_flag_detector.py  # Pattern matching + structural analysis
    ├── challenger.py         # Personalized challenge question selection
    ├── market_analyzer.py    # Market signals + competitive analysis
    ├── founder_fit.py        # Founder-idea fit scoring
    ├── scale_stress_test.py  # 2x/10x/100x stress testing
    ├── unit_economics.py     # Revenue model-specific economics
    └── mvp_advisor.py        # Ruthlessly scoped MVP recommendations
```

## Inspiration

- [IdeaProof.io](https://ideaproof.io/) — AI-powered idea validation with viability scoring
- [critical-briefs](https://github.com/Przemocny/critical-briefs) — Skeptical validation through structured dialogue with red flag detection

## License

MIT

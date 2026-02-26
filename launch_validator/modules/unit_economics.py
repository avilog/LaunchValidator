"""Unit economics analysis module."""

from __future__ import annotations

from launch_validator.models import StartupIdea, UnitEconomics, UserProfile


def _detect_model_type(idea: StartupIdea) -> str:
    text = idea.revenue_model.lower()
    if any(kw in text for kw in ["subscription", "saas", "monthly", "annual", "recurring"]):
        return "subscription"
    if any(kw in text for kw in ["transaction", "commission", "fee per", "take rate", "percentage"]):
        return "transaction"
    if any(kw in text for kw in ["advertising", "ads", "ad-supported", "cpm", "cpc"]):
        return "advertising"
    if any(kw in text for kw in ["freemium", "free tier", "premium"]):
        return "freemium"
    if any(kw in text for kw in ["license", "one-time", "perpetual"]):
        return "license"
    if any(kw in text for kw in ["marketplace", "platform fee"]):
        return "marketplace"
    return "unknown"


def analyze_unit_economics(idea: StartupIdea, profile: UserProfile) -> UnitEconomics:
    """Generate unit economics analysis and guidance."""
    model_type = _detect_model_type(idea)

    if model_type == "subscription":
        return UnitEconomics(
            estimated_cac=(
                "SaaS benchmarks: B2B self-serve ~$100-500, B2B sales-assisted ~$500-5,000, "
                "B2C ~$10-50. Where do you fall? How will you acquire customers?"
            ),
            estimated_ltv=(
                "LTV = ARPU × Average Customer Lifetime. For SaaS, if monthly churn is 5%, "
                "average lifetime ≈ 20 months. Calculate: monthly price × 20."
            ),
            ltv_cac_ratio=(
                "Healthy SaaS LTV:CAC ratio is ≥3:1. Below 3:1 means you're spending too much "
                "to acquire customers relative to their value. Calculate yours."
            ),
            gross_margin_estimate=(
                "SaaS gross margins typically 70-90%. Deduct hosting, API costs, support per user. "
                "If using AI/ML, compute costs can drop this to 40-60%."
            ),
            breakeven_analysis=(
                f"Monthly costs estimate: If your budget is ${profile.available_budget:,.0f} and you're "
                f"{'burning cash' if profile.runway_months > 0 else 'bootstrapping'}, "
                f"calculate: Fixed costs ÷ (Price - Variable cost per customer) = customers needed to break even."
            ),
            verdict="Subscription models have strong fundamentals IF you can keep churn below 5% monthly and CAC below 1/3 of LTV.",
        )

    if model_type == "transaction":
        return UnitEconomics(
            estimated_cac="Transaction-based: CAC is critical because each customer's value depends on repeat usage. Track cost per activated user, not just signups.",
            estimated_ltv="LTV = Average transaction value × Take rate × Transactions per customer per month × Average lifetime months.",
            ltv_cac_ratio="Aim for 3:1+. Transaction businesses often have lower LTV per customer but higher volume — ensure unit economics work at your average transaction size.",
            gross_margin_estimate="Marketplace/transaction businesses typically have 60-80% gross margins on the take rate. Factor in payment processing fees (2-3%), fraud, and refunds.",
            breakeven_analysis="Calculate: Monthly fixed costs ÷ (Average take per transaction × Transactions per month) = transactions needed to break even.",
            verdict="Transaction models need volume. If average transaction value is low, you need massive scale to be viable.",
        )

    if model_type == "advertising":
        return UnitEconomics(
            estimated_cac="Ad-supported models: you need MASSIVE free user bases. CAC for free users must be near-zero (organic/viral acquisition).",
            estimated_ltv="Revenue per user is typically $1-10/year for display ads, $5-50/year for targeted ads. You need millions of users.",
            ltv_cac_ratio="Ad models rarely achieve 3:1 LTV:CAC because per-user revenue is so low. This model requires near-zero CAC.",
            gross_margin_estimate="Ad-supported businesses: margins vary wildly. Content costs can erode margins quickly.",
            breakeven_analysis="If you need $10K/month to operate: at $5 RPM (revenue per 1000 impressions), you need 2M page views/month.",
            verdict="WARNING: Ad-supported models are extremely hard for startups. You need millions of engaged users. Consider alternative monetization.",
        )

    if model_type == "freemium":
        return UnitEconomics(
            estimated_cac="Freemium: Free users cost you money (hosting, support). Track both CAC for free users and conversion cost to paid.",
            estimated_ltv="Critical metric: free-to-paid conversion rate. Industry benchmark is 2-5%. If you convert 3% at $20/month, 100 free users = 3 paying = $60/month.",
            ltv_cac_ratio="Calculate separately: CAC to acquire free user, cost to serve free user, conversion rate to paid, and paid user LTV. All four numbers matter.",
            gross_margin_estimate="Watch out: free users erode margins. Ensure free tier has strict resource limits.",
            breakeven_analysis="Freemium break-even requires modeling: (Free users × Cost to serve) + Fixed costs must be covered by (Paid users × Revenue per paid user).",
            verdict="Freemium can work if conversion rates are >3% and free-tier costs are tightly controlled. Many startups misjudge the cost of supporting free users.",
        )

    # Unknown or unspecified model
    return UnitEconomics(
        estimated_cac="Cannot estimate CAC without a defined revenue model. This is your first task: pick a model.",
        estimated_ltv="Cannot estimate LTV without knowing what customers will pay and for how long.",
        ltv_cac_ratio="The golden rule: LTV should be ≥3× CAC. You need both numbers to calculate this.",
        gross_margin_estimate="Gross margin = (Revenue - Direct costs) / Revenue. Define your cost structure first.",
        breakeven_analysis=(
            f"With ${profile.available_budget:,.0f} available and {profile.runway_months or '?'} months of runway, "
            f"your burn rate ceiling is ${profile.available_budget / max(profile.runway_months, 1):,.0f}/month. "
            f"Every month without revenue eats into this."
        ),
        verdict="CRITICAL: Define your revenue model before building anything. How you make money shapes everything — features, pricing, acquisition channels, success metrics.",
    )

#!/usr/bin/env python3
"""Demo: validate a startup idea programmatically (non-interactive)."""

from launch_validator.engine import validate
from launch_validator.models import (
    ExperienceLevel,
    RiskTolerance,
    StartupIdea,
    TimeCommitment,
    UserProfile,
)
from launch_validator.report import print_report, save_report


def main():
    # ── Define Founder Profile ────────────────────────────────────────────
    profile = UserProfile(
        name="Alex Chen",
        technical_skills=ExperienceLevel.ADVANCED,
        business_skills=ExperienceLevel.INTERMEDIATE,
        domain_experience="fintech, payment processing",
        years_of_experience=8,
        available_budget=25000,
        time_commitment=TimeCommitment.FULL_TIME,
        risk_tolerance=RiskTolerance.HIGH,
        has_cofounders=True,
        cofounder_skills="technical, backend engineering, ML",
        ambitions="Build a $10M ARR fintech company",
        runway_months=14,
        network_strength="Strong fintech network, ex-Stripe and ex-Square contacts",
    )

    # ── Define Startup Idea ───────────────────────────────────────────────
    idea = StartupIdea(
        name="PayBridge",
        one_liner="Unified payment reconciliation for e-commerce sellers across multiple platforms",
        problem=(
            "E-commerce sellers on 3+ platforms (Shopify, Amazon, Etsy) spend 8-10 hours/week "
            "manually reconciling payments, fees, and refunds across platforms. Error rates "
            "average 5-8%, leading to lost revenue and tax filing problems."
        ),
        target_customer=(
            "Mid-size e-commerce sellers ($500K-$5M annual revenue) selling on 3+ platforms, "
            "typically with 2-10 employees and no dedicated finance team"
        ),
        solution=(
            "SaaS platform that auto-ingests transaction data from all major e-commerce "
            "platforms, reconciles payments/fees/refunds in real-time, flags discrepancies, "
            "and generates tax-ready financial reports"
        ),
        revenue_model="SaaS subscription: $99/month (up to 3 platforms), $199/month (unlimited platforms + tax reports)",
        unique_value_proposition=(
            "Only tool that reconciles across ALL major e-commerce platforms in real-time "
            "with <1% error rate, saving sellers 8+ hours/week and catching revenue leaks"
        ),
        existing_alternatives="A2X, Link My Books, manual spreadsheets, bookkeepers ($500-2000/month)",
        unfair_advantage=(
            "Co-founder built Stripe's reconciliation engine; proprietary data mapping "
            "layer handles platform API inconsistencies that competitors struggle with"
        ),
        stage="mvp",
        market_size_estimate="$4.2B accounting software market for e-commerce, growing 12% YoY",
        customer_validation=(
            "15 customer discovery interviews, 8 said 'very disappointed' if product disappeared, "
            "3 signed LOIs at $199/month, 47 waitlist signups from a landing page test"
        ),
    )

    # ── Run Validation ────────────────────────────────────────────────────
    report = validate(idea, profile)

    # ── Display Results ───────────────────────────────────────────────────
    print_report(report)

    # ── Save Report ───────────────────────────────────────────────────────
    path = save_report(report)
    print(f"\nReport saved to: {path}")


if __name__ == "__main__":
    main()

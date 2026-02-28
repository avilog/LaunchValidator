#!/usr/bin/env python3
"""Demo: validate a startup idea programmatically (non-interactive).

Supports both rule-based and LLM-powered analysis.

Usage:
    # Rule-based (default, no API key needed)
    PYTHONPATH=. python examples/demo.py

    # LLM-powered with OpenAI
    PYTHONPATH=. OPENAI_API_KEY=sk-... python examples/demo.py --provider openai

    # LLM-powered with Anthropic
    PYTHONPATH=. ANTHROPIC_API_KEY=sk-... python examples/demo.py --provider anthropic

    # LLM-powered with Google
    PYTHONPATH=. GOOGLE_API_KEY=... python examples/demo.py --provider google

    # LLM-powered with Ollama (local, no API key)
    PYTHONPATH=. python examples/demo.py --provider ollama

    # Disable cache
    PYTHONPATH=. OPENAI_API_KEY=sk-... python examples/demo.py --provider openai --no-cache

    # Import profile from LinkedIn (requires --provider and scrape extras)
    PYTHONPATH=. OPENAI_API_KEY=sk-... python examples/demo.py --provider openai --linkedin-url https://linkedin.com/in/someone

    # Import idea from startup website (requires --provider and scrape extras)
    PYTHONPATH=. OPENAI_API_KEY=sk-... python examples/demo.py --provider openai --website-url https://example.com
"""

import argparse
import os
import sys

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
    parser = argparse.ArgumentParser(description="LaunchValidator Demo")
    parser.add_argument(
        "--provider",
        choices=["openai", "anthropic", "google", "ollama"],
        default=None,
        help="LLM provider to use. If omitted, uses rule-based analysis.",
    )
    parser.add_argument(
        "--model",
        default="",
        help="Override the default model for the chosen provider.",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        default=False,
        help="Disable LLM response caching (cache is ON by default).",
    )
    parser.add_argument(
        "--ollama-host",
        default="",
        help="Ollama server URL (default: http://localhost:11434).",
    )
    parser.add_argument(
        "--linkedin-url",
        default="",
        help="Import founder profile from a LinkedIn URL (requires --provider and scrape extras).",
    )
    parser.add_argument(
        "--website-url",
        default="",
        help="Import startup idea from a website URL (requires --provider and scrape extras).",
    )
    args = parser.parse_args()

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
    if args.provider:
        from launch_validator.llm.config import LLMConfig, LLMProviderType, API_KEY_ENV_VARS
        from launch_validator.llm.providers import create_provider
        from launch_validator.llm_engine import validate_with_llm

        provider_type = LLMProviderType(args.provider)

        # Ollama doesn't need an API key
        api_key = ""
        if provider_type != LLMProviderType.OLLAMA:
            env_var = API_KEY_ENV_VARS[provider_type]
            api_key = os.environ.get(env_var, "")
            if not api_key:
                print(f"Error: Set {env_var} environment variable to use {args.provider} provider.")
                sys.exit(1)

        config = LLMConfig(
            provider=provider_type,
            api_key=api_key,
            model=args.model,
            use_cache=not args.no_cache,
            ollama_host=args.ollama_host,
        )
        provider = create_provider(config)
        print(f"Using LLM provider: {provider.name}")

        # ── Optional: import profile from LinkedIn ─────────────────────
        if args.linkedin_url:
            from launch_validator.scraper import fetch_linkedin_profile, extract_profile_from_linkedin

            print(f"Importing profile from: {args.linkedin_url}")
            markdown, css_data = fetch_linkedin_profile(args.linkedin_url)
            profile = extract_profile_from_linkedin(markdown, provider, css_data=css_data)
            print(f"Imported: {profile.name}")
            # Keep demo defaults for fields LinkedIn can't provide
            profile.available_budget = profile.available_budget or 25000
            profile.time_commitment = profile.time_commitment or TimeCommitment.FULL_TIME
            profile.risk_tolerance = profile.risk_tolerance or RiskTolerance.HIGH
            profile.runway_months = profile.runway_months or 14

        # ── Optional: import idea from website ─────────────────────────
        if args.website_url:
            from launch_validator.scraper import fetch_page, extract_idea_from_website

            print(f"Importing idea from: {args.website_url}")
            page_text = fetch_page(args.website_url)
            idea = extract_idea_from_website(page_text, provider)
            print(f"Imported: {idea.name} — {idea.one_liner}")

        report = validate_with_llm(idea, profile, provider)
    else:
        print("Using rule-based analysis (pass --provider to use an LLM)")
        report = validate(idea, profile)

    # ── Display Results ───────────────────────────────────────────────────
    print_report(report)

    # ── Save Report ───────────────────────────────────────────────────────
    path = save_report(report)
    print(f"\nReport saved to: {path}")


if __name__ == "__main__":
    main()

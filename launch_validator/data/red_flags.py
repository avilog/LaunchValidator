"""Red flags knowledge base — patterns of startup failure organized by severity.

Inspired by critical-briefs red flag system (fatal / serious / caution).
"""

from __future__ import annotations


# Each entry: (keyword_triggers, title, description, mitigation, category)
# keyword_triggers are lowercase phrases to match against idea/profile fields.

FATAL_RED_FLAGS: list[dict] = [
    {
        "triggers": ["no competition", "no competitors", "nobody else", "first to market", "no one does this"],
        "title": "No Competition Claimed",
        "description": (
            "Claiming zero competition usually means the market doesn't exist or you "
            "haven't looked hard enough. Every real problem has existing workarounds."
        ),
        "mitigation": "Map all alternatives including manual processes, spreadsheets, and 'doing nothing'.",
        "category": "market",
    },
    {
        "triggers": ["figure out monetization later", "monetize later", "free first", "revenue later",
                      "no revenue model", "not sure about revenue"],
        "title": "Monetization Deferred",
        "description": (
            "Building without a revenue hypothesis means you can't validate whether "
            "customers will pay. You risk building something nobody values enough to buy."
        ),
        "mitigation": "Define at least one pricing experiment you can run within the first 60 days.",
        "category": "financial",
    },
    {
        "triggers": ["go viral", "viral growth", "word of mouth only", "organic only"],
        "title": "Viral Growth as Strategy",
        "description": (
            "Viral growth is an outcome, not a strategy. Fewer than 0.1% of products "
            "achieve genuine virality. Without a concrete acquisition plan, you have nothing."
        ),
        "mitigation": "Design 2-3 paid and owned acquisition channels with estimated CAC.",
        "category": "market",
    },
    {
        "triggers": ["solution looking for a problem", "technology first", "because we can",
                      "cool technology", "blockchain for"],
        "title": "Solution Looking for a Problem",
        "description": (
            "Starting from technology rather than pain leads to products nobody asked for. "
            "The best startups start with a burning problem, not a shiny tool."
        ),
        "mitigation": "Interview 10 potential customers about their problem BEFORE discussing your solution.",
        "category": "product",
    },
    {
        "triggers": ["depends on partnership", "need google", "need apple", "need amazon",
                      "need facebook", "need meta", "platform dependency"],
        "title": "Fatal Dependency on Major Platform",
        "description": (
            "Building a business that requires a partnership with a tech giant is almost "
            "certainly doomed. They have no incentive to help and every incentive to build it themselves."
        ),
        "mitigation": "Design a version that works entirely independently, even if less powerful.",
        "category": "execution",
    },
    {
        "triggers": ["everyone", "all people", "anyone who", "everybody needs"],
        "title": "Targeting Everyone",
        "description": (
            "If everyone is your customer, nobody is. You can't build messaging, features, "
            "or pricing that resonates with 'everyone'. This signals a lack of customer understanding."
        ),
        "mitigation": "Define your ideal customer profile: job title, company size, specific pain, budget.",
        "category": "market",
    },
]


SERIOUS_RED_FLAGS: list[dict] = [
    {
        "triggers": ["better version", "like uber for", "like airbnb for", "x for y"],
        "title": "Clone Strategy Without Differentiation",
        "description": (
            "'Like X for Y' is a pitch hook, not a strategy. If your only plan is a clone "
            "with minor tweaks, you'll lose to the incumbent's distribution advantage."
        ),
        "mitigation": "Identify the structural reason the incumbent CAN'T serve your niche.",
        "category": "product",
    },
    {
        "triggers": ["build it and they will come", "if we build", "once it's built"],
        "title": "'Build It and They Will Come' Mentality",
        "description": (
            "Products don't sell themselves. Distribution is as important as the product. "
            "Many great products have died because nobody knew about them."
        ),
        "mitigation": "Plan your first 100 customers before writing a line of code.",
        "category": "market",
    },
    {
        "triggers": ["unrealistic timeline", "launch in a week", "ready in days",
                      "one month", "2 weeks"],
        "title": "Unrealistic Timeline",
        "description": (
            "Underestimating timelines is the #1 founder mistake. Software always takes "
            "2-3x longer than expected. This optimism blindspot kills morale and runway."
        ),
        "mitigation": "Triple your timeline estimate. Add buffer for testing, iteration, and unexpected problems.",
        "category": "execution",
    },
    {
        "triggers": ["solo founder", "doing it alone", "just me", "one person"],
        "title": "Solo Founder in Complex Space",
        "description": (
            "Solo founders face burnout, skill gaps, and slower execution. In a complex "
            "domain, the lack of a complementary co-founder is a significant risk."
        ),
        "mitigation": "Find an advisor, part-time co-founder, or at minimum a strong mentor in the domain.",
        "category": "team",
    },
    {
        "triggers": ["no validation", "haven't talked", "no customer", "no interviews",
                      "assume people want", "i think people need"],
        "title": "Zero Customer Validation",
        "description": (
            "You haven't spoken to a single potential customer. You're building on "
            "assumptions, not evidence. This is the #1 reason startups fail."
        ),
        "mitigation": "Conduct 10 problem-discovery interviews before building anything.",
        "category": "product",
    },
    {
        "triggers": ["part-time", "side project", "hobby", "nights and weekends"],
        "title": "Part-Time Commitment for Full-Time Problem",
        "description": (
            "Some ideas require full-time dedication to gain traction. Running this as a "
            "side project may mean you can never reach the intensity needed to win."
        ),
        "mitigation": "Honestly assess whether this idea can reach product-market fit part-time, or plan a transition date.",
        "category": "team",
    },
    {
        "triggers": ["complicated pricing", "complex revenue", "multiple revenue streams",
                      "freemium plus", "hybrid model"],
        "title": "Overly Complex Revenue Model",
        "description": (
            "Complex pricing confuses customers and complicates operations. If you can't "
            "explain how you make money in one sentence, it's too complicated for an early-stage startup."
        ),
        "mitigation": "Pick ONE revenue model for v1. You can add complexity once you have traction.",
        "category": "financial",
    },
    {
        "triggers": ["massive behavior change", "change how people", "new habit",
                      "people need to learn", "paradigm shift"],
        "title": "Requires Massive Behavior Change",
        "description": (
            "Products that require users to fundamentally change their behavior face enormous "
            "adoption friction. Humans prefer incremental improvement over revolution."
        ),
        "mitigation": "Design the product to fit INTO existing workflows, not to replace them entirely.",
        "category": "product",
    },
]


CAUTION_RED_FLAGS: list[dict] = [
    {
        "triggers": ["crowded market", "many competitors", "red ocean", "saturated"],
        "title": "Crowded Market Without Clear Edge",
        "description": (
            "Entering a crowded market is possible but requires a clear, defensible advantage. "
            "Without one, you'll compete on price and lose to better-funded competitors."
        ),
        "mitigation": "Define your wedge: the specific niche too small for incumbents to care about.",
        "category": "market",
    },
    {
        "triggers": ["regulated", "compliance", "legal", "government", "healthcare", "fintech",
                      "crypto", "gambling"],
        "title": "Regulatory Complexity",
        "description": (
            "Heavily regulated industries add time, cost, and legal risk. This isn't a "
            "dealbreaker, but you must account for it in timeline and budget."
        ),
        "mitigation": "Budget for legal counsel. Map regulatory requirements before building. Consider starting in a friendlier jurisdiction.",
        "category": "execution",
    },
    {
        "triggers": ["marketplace", "two-sided", "chicken and egg", "platform", "network effect"],
        "title": "Chicken-and-Egg / Two-Sided Market",
        "description": (
            "Marketplaces face the cold-start problem: you need supply to attract demand and "
            "vice versa. Most marketplace startups fail to solve this bootstrap challenge."
        ),
        "mitigation": "Plan to manually seed one side. Start in a single geography or niche.",
        "category": "execution",
    },
    {
        "triggers": ["hardware", "physical product", "manufacturing", "inventory"],
        "title": "Physical Product Complexity",
        "description": (
            "Hardware and physical products add supply chain, inventory, and logistics "
            "complexity that software-only businesses avoid."
        ),
        "mitigation": "Start with a software-first version or pre-order model to validate demand before manufacturing.",
        "category": "execution",
    },
    {
        "triggers": ["international", "global", "multiple countries", "worldwide"],
        "title": "Global Ambition from Day One",
        "description": (
            "Launching globally before nailing one market spreads resources too thin. "
            "Localization, compliance, and support vary wildly by country."
        ),
        "mitigation": "Dominate one city or country first, then expand methodically.",
        "category": "market",
    },
    {
        "triggers": ["no technical", "can't code", "need to hire", "outsource development"],
        "title": "No Technical Capability on Team",
        "description": (
            "A tech startup without technical founders relies entirely on outsourced "
            "development, which is expensive, slow, and hard to manage."
        ),
        "mitigation": "Find a technical co-founder, learn no-code tools, or validate demand before hiring developers.",
        "category": "team",
    },
]

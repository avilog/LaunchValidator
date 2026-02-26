"""Devil's Advocate challenge questions library.

Organized by category, inspired by critical-briefs' skeptical questioning methodology.
Each question includes why it matters and the risk if left unanswered.
"""

from __future__ import annotations

CHALLENGE_QUESTIONS: dict[str, list[dict]] = {
    "problem_validation": [
        {
            "question": "How do you KNOW this is a real problem? What concrete evidence do you have beyond your own experience?",
            "why_it_matters": "Most startup ideas are projections of the founder's own frustrations, not validated market needs.",
            "risk_if_unanswered": "You build something nobody actually wants — the #1 cause of startup death.",
        },
        {
            "question": "What is the current workaround people use? Why would they abandon it for your solution?",
            "why_it_matters": "If people have a workaround they're comfortable with, the switching cost may exceed your value proposition.",
            "risk_if_unanswered": "Customers stick with the status quo and your product gathers dust.",
        },
        {
            "question": "How frequently does this problem occur? Is it a daily pain or a yearly inconvenience?",
            "why_it_matters": "Frequency determines willingness to pay and engagement. Infrequent problems produce low-usage products.",
            "risk_if_unanswered": "You build for a problem people only think about once a year — too infrequent for a business.",
        },
        {
            "question": "Who is spending money TODAY to solve this problem — even imperfectly?",
            "why_it_matters": "Existing spend is the strongest signal that a market exists. No spend means no market.",
            "risk_if_unanswered": "You discover post-launch that nobody allocates budget for this category.",
        },
    ],
    "customer_clarity": [
        {
            "question": "You said your target is '{target_customer}' — can you name 5 SPECIFIC companies or people who would buy this?",
            "why_it_matters": "If you can't name specific customers, your target is too vague to sell to.",
            "risk_if_unanswered": "Your marketing speaks to nobody because it tries to speak to everybody.",
        },
        {
            "question": "What is your ideal customer's job title, company size, and annual budget for tools like this?",
            "why_it_matters": "Specificity drives every downstream decision: pricing, channels, messaging, features.",
            "risk_if_unanswered": "You waste months building features for the wrong audience.",
        },
        {
            "question": "How will you reach your first 10 customers? Not 10,000 — literally the first 10.",
            "why_it_matters": "If you can't acquire 10 customers manually, a scalable strategy won't save you.",
            "risk_if_unanswered": "You launch to silence. No users, no feedback, no momentum.",
        },
    ],
    "solution_fit": [
        {
            "question": "Why hasn't anyone built this before? And if they have, why did they fail?",
            "why_it_matters": "There's usually a reason this doesn't exist yet. Understanding that reason is critical.",
            "risk_if_unanswered": "You repeat someone else's expensive mistake.",
        },
        {
            "question": "What is the MINIMUM you could build to test whether customers will actually pay?",
            "why_it_matters": "Over-building before validation wastes time and money. The MVP should test ONE hypothesis.",
            "risk_if_unanswered": "You spend 6 months building when a landing page + waitlist would have answered the question.",
        },
        {
            "question": "Could this be done with a spreadsheet, a no-code tool, or manual service before building software?",
            "why_it_matters": "The best MVPs fake automation. If you can solve the problem manually for 10 users, do that first.",
            "risk_if_unanswered": "You over-invest in technology before proving the business model.",
        },
    ],
    "business_model": [
        {
            "question": "Walk me through the unit economics: what does it cost to acquire one customer, and how much do they pay you over their lifetime?",
            "why_it_matters": "If CAC > LTV, your business is a money furnace. This is the most fundamental business math.",
            "risk_if_unanswered": "You scale a money-losing operation and run out of cash faster.",
        },
        {
            "question": "At your target price point, how many customers do you need to cover basic operating costs?",
            "why_it_matters": "This reveals whether the market is large enough and the price is high enough to sustain the business.",
            "risk_if_unanswered": "You discover too late that you need 100,000 customers at $5/mo to break even.",
        },
        {
            "question": "What happens to your revenue if your biggest customer churns tomorrow?",
            "why_it_matters": "Customer concentration risk can kill a startup overnight.",
            "risk_if_unanswered": "One lost customer wipes out your runway.",
        },
    ],
    "competition": [
        {
            "question": "Who are the 3 closest competitors, and why would a customer choose YOU over them?",
            "why_it_matters": "If you can't articulate differentiation in one sentence, customers won't understand it either.",
            "risk_if_unanswered": "You compete on features and lose to someone with more resources.",
        },
        {
            "question": "What stops a well-funded competitor from copying your idea in 6 months?",
            "why_it_matters": "Ideas are cheap. Moats (network effects, data, brand, switching costs) are what matter.",
            "risk_if_unanswered": "A bigger player launches a copycat and out-spends you into oblivion.",
        },
        {
            "question": "What would you do if tomorrow a YC startup launched the exact same thing with $2M in funding?",
            "why_it_matters": "This thought experiment reveals how defensible your position truly is.",
            "risk_if_unanswered": "You have no contingency plan when competition inevitably arrives.",
        },
    ],
    "execution_risk": [
        {
            "question": "What are the 3 riskiest assumptions in your plan, and how will you test each one within 30 days?",
            "why_it_matters": "Every startup is a bundle of assumptions. Identifying and testing the riskiest ones first saves time.",
            "risk_if_unanswered": "You build the whole thing only to discover a fatal assumption was wrong.",
        },
        {
            "question": "If this fails, what will be the most likely reason?",
            "why_it_matters": "Pre-mortem thinking forces honesty about weaknesses you're tempted to ignore.",
            "risk_if_unanswered": "You're blindsided by a failure mode you could have anticipated.",
        },
        {
            "question": "What happens to this business at 10x and 100x the number of users? What breaks first?",
            "why_it_matters": "Scale exposes bottlenecks in operations, technology, support, and unit economics.",
            "risk_if_unanswered": "Success kills you — you can't handle the growth you worked so hard to get.",
        },
    ],
    "founder_fit": [
        {
            "question": "Why are YOU the right person to build this? What unique insight or advantage do you have?",
            "why_it_matters": "Founder-market fit is one of the strongest predictors of success.",
            "risk_if_unanswered": "You're competing in a domain where others have 10x your context and network.",
        },
        {
            "question": "What critical skills does this require that you don't have? How will you fill those gaps?",
            "why_it_matters": "Unaddressed skill gaps become the bottleneck that stalls everything.",
            "risk_if_unanswered": "Key decisions are made by someone without the expertise to make them well.",
        },
        {
            "question": "Can you sustain this for 3-5 years even if growth is slow? What's your personal runway?",
            "why_it_matters": "Most startups take 3-7 years. If you'll quit after 12 months, the economics don't work.",
            "risk_if_unanswered": "You abandon the startup just as it was about to gain traction.",
        },
    ],
}

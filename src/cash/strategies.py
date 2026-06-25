"""Strategy database and scoring logic for the Cash Creator Agent."""

from __future__ import annotations

import dataclasses
from typing import List, Optional, Set


@dataclasses.dataclass
class Strategy:
    """A single monetisation / income strategy."""

    id: str
    title: str
    description: str
    steps: List[str]
    # How much capital is needed to start (0 = none, 1 = low, 2 = medium, 3 = high)
    capital_required: int
    # Minimum hours per week the user needs to commit
    hours_per_week: int
    # Tags that match user skills/interests
    skill_tags: Set[str]
    # Expected monthly income range (low, high) in USD
    income_range: tuple[int, int]
    # Time to first income (weeks)
    time_to_income_weeks: int

    def score(
        self,
        user_capital: int,
        user_hours: int,
        user_skills: Set[str],
    ) -> float:
        """Return a relevance score [0, 1] for the given user profile."""
        score = 0.0

        # Capital fit (can the user afford to start?)
        if self.capital_required <= user_capital:
            score += 0.25
        else:
            return 0.0  # hard disqualify – can't start without capital

        # Hours fit (does the user have enough time?)
        if self.hours_per_week <= user_hours:
            score += 0.25
        else:
            # Partial credit for near-fits
            ratio = user_hours / max(self.hours_per_week, 1)
            score += 0.25 * ratio

        # Skill match
        if self.skill_tags:
            matched = len(self.skill_tags & user_skills)
            skill_score = matched / len(self.skill_tags)
            score += 0.50 * skill_score

        return round(score, 4)


# ---------------------------------------------------------------------------
# Strategy catalogue
# ---------------------------------------------------------------------------

STRATEGIES: List[Strategy] = [
    Strategy(
        id="freelance_writing",
        title="Freelance Writing / Copywriting",
        description=(
            "Write articles, blog posts, marketing copy, or technical content "
            "for clients on platforms like Upwork, Fiverr, or direct outreach."
        ),
        steps=[
            "Create profiles on Upwork and Fiverr.",
            "Write 2–3 portfolio samples in your niche.",
            "Apply to 10 jobs per day with personalised proposals.",
            "Deliver quality work and collect reviews.",
            "Raise rates after the first 5-star reviews.",
        ],
        capital_required=0,
        hours_per_week=10,
        skill_tags={"writing", "english", "communication", "marketing", "seo", "content"},
        income_range=(500, 5000),
        time_to_income_weeks=2,
    ),
    Strategy(
        id="freelance_dev",
        title="Freelance Software Development",
        description=(
            "Offer programming services – web development, scripts, APIs, "
            "automation – to businesses and individuals."
        ),
        steps=[
            "Pick a niche (e.g., React frontends, Python automation, WordPress).",
            "Build 2–3 portfolio projects and host them publicly.",
            "List services on Upwork, Toptal, or LinkedIn.",
            "Respond to leads within an hour for a competitive edge.",
            "Aim for long-term retainer relationships.",
        ],
        capital_required=0,
        hours_per_week=15,
        skill_tags={"programming", "coding", "python", "javascript", "web", "software", "tech"},
        income_range=(1000, 10000),
        time_to_income_weeks=2,
    ),
    Strategy(
        id="online_tutoring",
        title="Online Tutoring",
        description=(
            "Teach subjects you know well (maths, science, languages, music, "
            "coding) via Zoom or platforms like Wyzant, Tutor.com, or Preply."
        ),
        steps=[
            "Identify the subject(s) you can teach confidently.",
            "Sign up on 1–2 tutoring platforms.",
            "Set competitive rates and write a compelling bio.",
            "Offer a discounted first session to build reviews.",
            "Grow through referrals and increase rates gradually.",
        ],
        capital_required=0,
        hours_per_week=5,
        skill_tags={"teaching", "education", "maths", "science", "languages", "music", "coding"},
        income_range=(400, 3000),
        time_to_income_weeks=1,
    ),
    Strategy(
        id="print_on_demand",
        title="Print-on-Demand Store",
        description=(
            "Design t-shirts, mugs, phone cases etc. and sell them through "
            "Printful + Etsy or Redbubble without holding any inventory."
        ),
        steps=[
            "Open a free Redbubble or Merch by Amazon account.",
            "Research trending niches (pets, hobbies, fandoms).",
            "Create 20–30 designs using Canva or Adobe Express.",
            "Upload and optimise listings with SEO-friendly titles.",
            "Scale winning designs with paid Pinterest/TikTok ads.",
        ],
        capital_required=0,
        hours_per_week=8,
        skill_tags={"design", "art", "graphic design", "creative", "illustration"},
        income_range=(100, 3000),
        time_to_income_weeks=4,
    ),
    Strategy(
        id="youtube_channel",
        title="YouTube Channel",
        description=(
            "Build a YouTube channel around a topic you're passionate about "
            "and monetise through ads, sponsorships, and merchandise."
        ),
        steps=[
            "Choose a specific niche with growing search interest.",
            "Publish one video per week consistently for 3 months.",
            "Optimise titles, thumbnails, and descriptions for search.",
            "Apply for the YouTube Partner Program at 1 000 subscribers.",
            "Reach out to brands for sponsorships once you hit 5 000 subs.",
        ],
        capital_required=1,
        hours_per_week=10,
        skill_tags={"video", "content creation", "editing", "presenting", "entertainment"},
        income_range=(0, 5000),
        time_to_income_weeks=20,
    ),
    Strategy(
        id="dropshipping",
        title="Dropshipping E-Commerce",
        description=(
            "Run an online store (Shopify) where suppliers ship products directly "
            "to customers – no inventory needed."
        ),
        steps=[
            "Research high-demand, low-competition products on AliExpress.",
            "Set up a Shopify store (~$29/month).",
            "Import products with DSers or AutoDS.",
            "Run Facebook or TikTok ads with a small test budget.",
            "Optimise ads based on data and scale winners.",
        ],
        capital_required=1,
        hours_per_week=15,
        skill_tags={"marketing", "ecommerce", "advertising", "business", "sales"},
        income_range=(0, 8000),
        time_to_income_weeks=6,
    ),
    Strategy(
        id="social_media_mgmt",
        title="Social Media Management",
        description=(
            "Manage Instagram, LinkedIn, or TikTok accounts for small businesses "
            "that lack the time or expertise to do it themselves."
        ),
        steps=[
            "Define your service packages (content calendar, posting, engagement).",
            "Reach out to 10 local businesses via LinkedIn or cold email.",
            "Offer a free 2-week trial to close the first client.",
            "Use scheduling tools (Buffer, Later) to streamline your workflow.",
            "Upsell ad management once trust is established.",
        ],
        capital_required=0,
        hours_per_week=10,
        skill_tags={"social media", "marketing", "writing", "content", "photography"},
        income_range=(500, 4000),
        time_to_income_weeks=2,
    ),
    Strategy(
        id="virtual_assistant",
        title="Virtual Assistant",
        description=(
            "Provide remote admin, scheduling, research, or inbox-management "
            "support to busy entrepreneurs."
        ),
        steps=[
            "List the admin tasks you're proficient in.",
            "Create a profile on Belay, Time Etc, or Upwork.",
            "Set an introductory rate and apply for 5 jobs per day.",
            "Over-deliver for early clients to earn 5-star reviews.",
            "Specialise (e.g., Notion VA, executive assistant) to command higher rates.",
        ],
        capital_required=0,
        hours_per_week=15,
        skill_tags={"admin", "organisation", "communication", "research", "scheduling"},
        income_range=(600, 3000),
        time_to_income_weeks=2,
    ),
    Strategy(
        id="stock_photography",
        title="Stock Photography / Videography",
        description=(
            "Upload your photos or short video clips to Shutterstock, Adobe Stock, "
            "and Getty and earn royalties on every download."
        ),
        steps=[
            "Curate your best 50+ photos/clips.",
            "Submit to Shutterstock, Adobe Stock, and Alamy.",
            "Use keyword-rich titles and descriptions.",
            "Shoot in-demand categories: business, food, lifestyle, nature.",
            "Upload consistently – more assets = more passive income.",
        ],
        capital_required=0,
        hours_per_week=5,
        skill_tags={"photography", "videography", "art", "creative"},
        income_range=(50, 2000),
        time_to_income_weeks=4,
    ),
    Strategy(
        id="consulting",
        title="Consulting / Coaching",
        description=(
            "Monetise your professional expertise by offering one-to-one "
            "consulting sessions or group coaching programmes."
        ),
        steps=[
            "Define your specific area of expertise and target audience.",
            "Create a simple landing page (Carrd or Notion).",
            "Offer a free discovery call to convert prospects.",
            "Charge per session or bundle 4-week programmes.",
            "Collect testimonials and use them in outreach.",
        ],
        capital_required=0,
        hours_per_week=5,
        skill_tags={"business", "finance", "management", "leadership", "coaching", "expertise"},
        income_range=(500, 10000),
        time_to_income_weeks=2,
    ),
    Strategy(
        id="affiliate_marketing",
        title="Affiliate Marketing",
        description=(
            "Promote other companies' products via a blog, newsletter, or social "
            "media and earn commissions on sales you refer."
        ),
        steps=[
            "Pick a niche aligned with your existing audience or interests.",
            "Join affiliate programmes: Amazon Associates, ShareASale, Impact.",
            "Publish comparison articles or review videos with affiliate links.",
            "Drive traffic through SEO, Pinterest, or email newsletters.",
            "Scale by building an email list and promoting high-commission offers.",
        ],
        capital_required=0,
        hours_per_week=10,
        skill_tags={"writing", "seo", "marketing", "blogging", "content"},
        income_range=(0, 5000),
        time_to_income_weeks=12,
    ),
    Strategy(
        id="digital_products",
        title="Sell Digital Products",
        description=(
            "Create once and sell infinitely: e-books, templates, presets, "
            "courses, or spreadsheet tools via Gumroad or your own site."
        ),
        steps=[
            "Identify a problem your target audience has.",
            "Create a high-quality digital product that solves it.",
            "List it on Gumroad (free to start).",
            "Drive traffic with free content (blog, TikTok, LinkedIn).",
            "Add an email sequence to convert subscribers into buyers.",
        ],
        capital_required=0,
        hours_per_week=8,
        skill_tags={"writing", "design", "teaching", "expertise", "content"},
        income_range=(100, 8000),
        time_to_income_weeks=6,
    ),
]

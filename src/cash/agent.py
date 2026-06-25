"""Core Cash Creator Agent logic – ranks strategies and formats results.

Two modes of operation
-----------------------
LLM mode  – when OPENAI_API_KEY is set, GPT-4o generates personalised
             strategies dynamically.
Static mode – falls back to the built-in strategy catalogue when no API
              key is present or when the API call fails.
"""

from __future__ import annotations

import textwrap
from typing import List, Optional, Tuple

from .profiler import UserProfile
from .strategies import STRATEGIES, Strategy


# ---------------------------------------------------------------------------
# Static catalogue helpers
# ---------------------------------------------------------------------------

def rank_strategies(profile: UserProfile) -> List[Tuple[Strategy, float]]:
    """Return static catalogue strategies sorted by relevance score (desc)."""
    scored = [
        (strategy, strategy.score(profile.capital_level, profile.hours_per_week, profile.skills))
        for strategy in STRATEGIES
    ]
    scored = [(s, sc) for s, sc in scored if sc > 0]
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored


def _format_income_range(low: int, high: int) -> str:
    return f"${low:,}–${high:,}/month"


def _bar(score: float, width: int = 20) -> str:
    filled = round(score * width)
    return "[" + "█" * filled + "░" * (width - filled) + f"] {score * 100:.0f}%"


def render_results(profile: UserProfile, ranked: List[Tuple[Strategy, float]]) -> str:
    """Produce a human-readable report from the static catalogue results."""
    lines: List[str] = []

    lines.append("")
    lines.append("=" * 64)
    lines.append("  YOUR PERSONALISED INCOME STRATEGIES  [static mode]")
    lines.append("=" * 64)
    _append_profile_summary(lines, profile)

    if not ranked:
        lines.append(
            "  No matching strategies found for your current profile.\n"
            "  Consider expanding your available hours or capital."
        )
        return "\n".join(lines)

    top = ranked[:5]
    lines.append(f"  Top {len(top)} strategies for you:\n")

    for rank, (strategy, score) in enumerate(top, start=1):
        fits_goal = strategy.income_range[1] >= profile.goal_monthly_usd
        goal_note = "Can meet your income goal" if fits_goal else "May not fully meet your income goal"
        fits_time = (strategy.time_to_income_weeks / 4) <= profile.timeframe_months
        time_note = (
            "Income expected within your timeframe"
            if fits_time
            else f"First income may take ~{strategy.time_to_income_weeks} weeks"
        )

        lines.append(f"  {'─' * 60}")
        lines.append(f"  #{rank}  {strategy.title}")
        lines.append(f"       Match: {_bar(score)}")
        lines.append(f"       Income range: {_format_income_range(*strategy.income_range)}")
        lines.append(f"       Time to first income: ~{strategy.time_to_income_weeks} week(s)")
        lines.append(f"       Hours needed/week: {strategy.hours_per_week}+")
        lines.append(f"       {goal_note}")
        lines.append(f"       {time_note}")
        lines.append("")
        lines.append(f"       {textwrap.fill(strategy.description, width=58, subsequent_indent='       ')}")
        lines.append("")
        lines.append("       ACTION STEPS:")
        for i, step in enumerate(strategy.steps, start=1):
            lines.append(
                f"       {i}. {textwrap.fill(step, width=55, subsequent_indent='          ')}"
            )
        lines.append("")

    lines.append("  " + "─" * 60)
    lines.append(
        "\n  Pro tip: Start with the #1 strategy and commit for at least\n"
        "  90 days before evaluating results or switching focus.\n"
    )
    lines.append("=" * 64)
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# LLM-powered rendering
# ---------------------------------------------------------------------------

def render_llm_results(profile: UserProfile, strategies: List[dict]) -> str:
    """Produce a human-readable report from GPT-4o strategy objects."""
    lines: List[str] = []

    lines.append("")
    lines.append("=" * 64)
    lines.append("  YOUR PERSONALISED INCOME STRATEGIES  [AI-powered]")
    lines.append("=" * 64)
    _append_profile_summary(lines, profile)

    if not strategies:
        lines.append("  No strategies returned by the AI.  Try again or check your API key.")
        return "\n".join(lines)

    lines.append(f"  Top {len(strategies)} AI-generated strategies for you:\n")

    for rank, s in enumerate(strategies, start=1):
        title = s.get("title", "Strategy")
        match_pct = int(s.get("match_percent", 0))
        desc = s.get("description", "")
        income_low = int(s.get("income_range_low", 0))
        income_high = int(s.get("income_range_high", 0))
        ttw = int(s.get("time_to_income_weeks", 0))
        hpw = int(s.get("hours_per_week", 0))
        meets_goal = s.get("meets_income_goal", False)
        meets_time = s.get("meets_timeframe", False)
        steps: List[str] = s.get("steps", [])
        pro_tip: str = s.get("pro_tip", "")

        match_bar = _bar(match_pct / 100)

        lines.append(f"  {'─' * 60}")
        lines.append(f"  #{rank}  {title}")
        lines.append(f"       Match: {match_bar}")
        lines.append(f"       Income range: {_format_income_range(income_low, income_high)}")
        lines.append(f"       Time to first income: ~{ttw} week(s)")
        lines.append(f"       Hours needed/week: {hpw}+")
        lines.append(f"       {'Can meet your income goal' if meets_goal else 'May not meet your income goal'}")
        lines.append(f"       {'Income expected within your timeframe' if meets_time else f'First income may take ~{ttw} weeks'}")
        lines.append("")
        if desc:
            lines.append(f"       {textwrap.fill(desc, width=58, subsequent_indent='       ')}")
            lines.append("")
        if steps:
            lines.append("       ACTION STEPS:")
            for i, step in enumerate(steps, start=1):
                lines.append(
                    f"       {i}. {textwrap.fill(step, width=55, subsequent_indent='          ')}"
                )
            lines.append("")
        if pro_tip:
            lines.append(
                f"       PRO TIP: {textwrap.fill(pro_tip, width=54, subsequent_indent='                ')}"
            )
            lines.append("")

    lines.append("  " + "─" * 60)
    lines.append(
        "\n  Pro tip: Start with the #1 strategy and commit for at least\n"
        "  90 days before evaluating results or switching focus.\n"
    )
    lines.append("=" * 64)
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Unified entry point
# ---------------------------------------------------------------------------

def run(profile: UserProfile) -> str:
    """Generate and return a strategy report, using LLM if available.

    Tries GPT-4o first; on failure silently falls back to the static
    catalogue.  Returns the formatted report as a string.
    """
    from . import llm  # local import to avoid mandatory dep at load time

    if llm.is_available():
        llm_strategies = llm.generate_strategies(profile)
        if llm_strategies:
            return render_llm_results(profile, llm_strategies)
        # Fall through to static on LLM failure

    ranked = rank_strategies(profile)
    return render_results(profile, ranked)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _append_profile_summary(lines: List[str], profile: UserProfile) -> None:
    capital_label = {0: "none", 1: "low", 2: "medium", 3: "high"}.get(profile.capital_level, str(profile.capital_level))
    lines.append(
        f"\n  Skills:      {', '.join(sorted(profile.skills)) or 'not specified'}"
        f"\n  Hours/week:  {profile.hours_per_week}"
        f"\n  Capital:     {capital_label}"
        f"\n  Goal:        ${profile.goal_monthly_usd:,}/month"
        f"\n  Timeframe:   {profile.timeframe_months} month(s)"
    )
    lines.append("")

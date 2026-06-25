"""Core Cash Creator Agent logic – ranks strategies and formats results."""

from __future__ import annotations

import textwrap
from typing import List, Tuple

from .profiler import UserProfile
from .strategies import STRATEGIES, Strategy


def rank_strategies(profile: UserProfile) -> List[Tuple[Strategy, float]]:
    """Return strategies sorted by relevance score (descending)."""
    scored = [
        (strategy, strategy.score(profile.capital_level, profile.hours_per_week, profile.skills))
        for strategy in STRATEGIES
    ]
    # Filter out zero-score entries (hard disqualified)
    scored = [(s, sc) for s, sc in scored if sc > 0]
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored


def _format_income_range(low: int, high: int) -> str:
    def _fmt(v: int) -> str:
        return f"${v:,}"

    return f"{_fmt(low)}–{_fmt(high)}/month"


def _bar(score: float, width: int = 20) -> str:
    filled = round(score * width)
    return "[" + "█" * filled + "░" * (width - filled) + f"] {score * 100:.0f}%"


def render_results(profile: UserProfile, ranked: List[Tuple[Strategy, float]]) -> str:
    """Produce a human-readable results report."""
    lines: List[str] = []

    lines.append("")
    lines.append("=" * 64)
    lines.append("  YOUR PERSONALISED INCOME STRATEGIES")
    lines.append("=" * 64)
    lines.append(
        f"\n  Skills:      {', '.join(sorted(profile.skills)) or 'not specified'}"
        f"\n  Hours/week:  {profile.hours_per_week}"
        f"\n  Capital:     {profile.capital_level} "
        f"({'none' if profile.capital_level == 0 else 'low' if profile.capital_level == 1 else 'medium' if profile.capital_level == 2 else 'high'})"
        f"\n  Goal:        ${profile.goal_monthly_usd:,}/month"
        f"\n  Timeframe:   {profile.timeframe_months} month(s)"
    )
    lines.append("")

    if not ranked:
        lines.append(
            "  No matching strategies found for your current profile.\n"
            "  Consider expanding your available hours or capital."
        )
        return "\n".join(lines)

    top = ranked[:5]  # Show top 5

    lines.append(f"  Top {len(top)} strategies for you:\n")

    for rank, (strategy, score) in enumerate(top, start=1):
        fits_goal = strategy.income_range[1] >= profile.goal_monthly_usd
        goal_note = "  Can meet your income goal" if fits_goal else "  May not fully meet your income goal"
        time_note = (
            "  Income expected within your timeframe"
            if (strategy.time_to_income_weeks / 4) <= profile.timeframe_months
            else f"  First income may take ~{strategy.time_to_income_weeks} weeks"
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

"""Interactive user profiling for the Cash Creator Agent."""

from __future__ import annotations

import dataclasses
from typing import Set


@dataclasses.dataclass
class UserProfile:
    """Collected information about the user."""

    skills: Set[str]
    hours_per_week: int
    # 0 = none, 1 = low (<$200), 2 = medium (<$1 000), 3 = high (>=$1 000)
    capital_level: int
    goal_monthly_usd: int
    timeframe_months: int


_CAPITAL_MAP = {
    "0": 0,
    "1": 1,
    "2": 2,
    "3": 3,
}

_CAPITAL_LABELS = {
    0: "none ($0)",
    1: "low (up to $200)",
    2: "medium (up to $1 000)",
    3: "high ($1 000+)",
}


def _prompt(question: str, *, required: bool = True) -> str:
    """Ask a question and return the stripped answer."""
    while True:
        answer = input(f"\n{question} ").strip()
        if answer or not required:
            return answer
        print("  (This field is required – please enter a value.)")


def _prompt_int(question: str, min_val: int = 0, max_val: int = 10_000) -> int:
    while True:
        raw = _prompt(question)
        try:
            value = int(raw)
            if min_val <= value <= max_val:
                return value
            print(f"  Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("  Please enter a whole number.")


def collect_profile() -> UserProfile:
    """Walk the user through a short intake questionnaire and return a profile."""
    print()
    print("=" * 60)
    print("  CASH CREATOR AGENT  –  Income Strategy Generator")
    print("=" * 60)
    print(
        "\nAnswer a few quick questions and I'll suggest the best ways\n"
        "for YOU to generate income based on your skills and situation.\n"
    )

    # --- Skills ---
    print("1. What skills or interests do you have?")
    print(
        "   Examples: writing, coding, design, photography, teaching,\n"
        "   marketing, video, social media, music, admin, finance …"
    )
    skills_raw = _prompt("   Enter your skills (comma-separated):")
    skills: Set[str] = {s.strip().lower() for s in skills_raw.split(",") if s.strip()}

    # --- Hours ---
    hours = _prompt_int(
        "2. How many hours per week can you dedicate to a new income stream? (e.g. 10)",
        min_val=1,
        max_val=168,
    )

    # --- Capital ---
    print("\n3. How much start-up capital do you have available?")
    for key, label in _CAPITAL_LABELS.items():
        print(f"   [{key}] {label}")
    while True:
        capital_raw = _prompt("   Enter 0, 1, 2, or 3:")
        if capital_raw in _CAPITAL_MAP:
            capital_level = _CAPITAL_MAP[capital_raw]
            break
        print("  Please enter 0, 1, 2, or 3.")

    # --- Goal ---
    goal = _prompt_int(
        "4. What monthly income (USD) are you aiming for? (e.g. 1000)",
        min_val=1,
        max_val=1_000_000,
    )

    # --- Timeframe ---
    timeframe = _prompt_int(
        "5. Over how many months are you willing to build this? (e.g. 3)",
        min_val=1,
        max_val=120,
    )

    return UserProfile(
        skills=skills,
        hours_per_week=hours,
        capital_level=capital_level,
        goal_monthly_usd=goal,
        timeframe_months=timeframe,
    )

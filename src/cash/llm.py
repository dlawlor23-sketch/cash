"""OpenAI GPT-4o integration for the Cash Creator Agent.

When OPENAI_API_KEY is set, the agent uses GPT-4o to generate rich,
highly personalised monetisation strategies.  If the key is absent or
the call fails, the agent silently falls back to the static catalogue.
"""

from __future__ import annotations

import json
import os
import textwrap
from typing import Iterator, List, Optional

from .profiler import UserProfile

_MODEL = "gpt-4o"

_SYSTEM_PROMPT = textwrap.dedent(
    """\
    You are the Cash Creator Agent — a world-class financial coach and
    entrepreneurship advisor.  Your job is to generate highly personalised,
    actionable income and monetisation strategies for users based on their
    unique profile.

    Rules:
    - Return ONLY valid JSON — no markdown fences, no extra text.
    - Always return between 5 and 7 strategy objects.
    - Each strategy must be realistic, specific, and actionable.
    - Tailor every strategy tightly to the user's actual skills and situation.
    - Order strategies from most to least recommended.
    - Income ranges must be realistic: do NOT oversell.
    - Steps must be concrete tasks someone can start TODAY.

    Output schema (JSON array):
    [
      {
        "title": "Strategy name (short)",
        "match_percent": 85,
        "description": "2-3 sentence description tailored to user's profile",
        "income_range_low": 500,
        "income_range_high": 3000,
        "time_to_income_weeks": 2,
        "hours_per_week": 10,
        "steps": [
          "Step 1 ...",
          "Step 2 ...",
          "Step 3 ...",
          "Step 4 ...",
          "Step 5 ..."
        ],
        "meets_income_goal": true,
        "meets_timeframe": true,
        "pro_tip": "One specific insider tip for this user."
      }
    ]
    """
)


def _build_user_message(profile: UserProfile) -> str:
    capital_labels = {0: "none ($0)", 1: "low (up to $200)", 2: "medium (up to $1,000)", 3: "high ($1,000+)"}
    return textwrap.dedent(
        f"""\
        User profile:
        - Skills / interests: {', '.join(sorted(profile.skills)) or 'not specified'}
        - Available hours per week: {profile.hours_per_week}
        - Start-up capital: {capital_labels.get(profile.capital_level, str(profile.capital_level))}
        - Monthly income goal: ${profile.goal_monthly_usd:,}
        - Timeframe to build income: {profile.timeframe_months} month(s)

        Generate personalised income strategies for this person.
        """
    )


def _parse_response(raw: str) -> Optional[List[dict]]:
    """Parse the JSON array returned by the model."""
    try:
        data = json.loads(raw)
        if isinstance(data, list) and data:
            return data
    except json.JSONDecodeError:
        # Try to extract JSON array from the text (model may add commentary)
        import re
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
                if isinstance(data, list) and data:
                    return data
            except json.JSONDecodeError:
                pass
    return None


def is_available() -> bool:
    """Return True when an OpenAI API key is configured."""
    return bool(os.environ.get("OPENAI_API_KEY"))


def generate_strategies(profile: UserProfile) -> Optional[List[dict]]:
    """Call GPT-4o and return parsed strategy list, or None on failure."""
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return None

    if not is_available():
        return None

    client = OpenAI()  # reads OPENAI_API_KEY from environment

    try:
        response = client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_message(profile)},
            ],
            temperature=0.7,
            max_tokens=2048,
            response_format={"type": "json_object"},
        )
    except Exception:
        return None

    raw = response.choices[0].message.content or ""

    # The model may wrap the array in an object key
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            # Find the first list value
            for v in obj.values():
                if isinstance(v, list):
                    raw = json.dumps(v)
                    break
    except json.JSONDecodeError:
        pass

    return _parse_response(raw)


def stream_strategies(profile: UserProfile) -> Iterator[str]:
    """Stream GPT-4o tokens for the strategy generation call.

    Yields raw text chunks.  Returns an empty iterator if unavailable.
    """
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return

    if not is_available():
        return

    client = OpenAI()

    try:
        stream = client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_message(profile)},
            ],
            temperature=0.7,
            max_tokens=2048,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
    except Exception:
        return

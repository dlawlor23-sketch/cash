"""Command-line entry point for the Cash Creator Agent."""

from __future__ import annotations

import sys


def main() -> None:
    """Run the interactive Cash Creator Agent."""
    try:
        from . import llm
        from .agent import run
        from .profiler import collect_profile

        profile = collect_profile()

        # Show mode indicator before the (potentially slow) LLM call
        if llm.is_available():
            print("\n  [AI mode] Generating personalised strategies with GPT-4o…", flush=True)
        else:
            print(
                "\n  [Static mode] OPENAI_API_KEY not set – using built-in strategy catalogue.",
                flush=True,
            )

        print(run(profile))

    except KeyboardInterrupt:
        print("\n\n  Session ended. Good luck on your income journey!\n")
        sys.exit(0)
    except EOFError:
        print("\n  [Cash Creator Agent] Non-interactive mode not supported. Run in a terminal.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

"""Command-line entry point for the Cash Creator Agent."""

from __future__ import annotations

import sys


def main() -> None:
    """Run the interactive Cash Creator Agent."""
    try:
        from .agent import rank_strategies, render_results
        from .profiler import collect_profile

        profile = collect_profile()
        ranked = rank_strategies(profile)
        print(render_results(profile, ranked))

    except KeyboardInterrupt:
        print("\n\n  Session ended. Good luck on your income journey!\n")
        sys.exit(0)
    except EOFError:
        # Non-interactive mode (e.g. piped input)
        print("\n  [Cash Creator Agent] Non-interactive mode not supported. Run in a terminal.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()

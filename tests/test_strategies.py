"""Tests for the strategy scoring and ranking engine."""

import sys
import os
import unittest

# Ensure src is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cash.strategies import STRATEGIES, Strategy
from cash.profiler import UserProfile
from cash.agent import rank_strategies, render_results


def make_profile(**kwargs) -> UserProfile:
    defaults = dict(
        skills=set(),
        hours_per_week=20,
        capital_level=1,
        goal_monthly_usd=1000,
        timeframe_months=3,
    )
    defaults.update(kwargs)
    return UserProfile(**defaults)


class TestStrategyScore(unittest.TestCase):
    def test_zero_score_when_capital_insufficient(self):
        """Strategy requiring capital=1 scores 0 when user has capital=0."""
        strategy = next(s for s in STRATEGIES if s.capital_required == 1)
        score = strategy.score(user_capital=0, user_hours=40, user_skills=set())
        self.assertEqual(score, 0.0)

    def test_perfect_skill_match_boosts_score(self):
        s = STRATEGIES[0]  # freelance_writing
        score_with_skills = s.score(0, 40, s.skill_tags.copy())
        score_no_skills = s.score(0, 40, set())
        self.assertGreater(score_with_skills, score_no_skills)

    def test_score_bounded(self):
        for strategy in STRATEGIES:
            score = strategy.score(3, 40, strategy.skill_tags.copy())
            self.assertGreaterEqual(score, 0.0, f"Score below 0 for {strategy.id}")
            self.assertLessEqual(score, 1.0, f"Score above 1 for {strategy.id}")

    def test_no_skill_tags_strategy_scores_positively_if_capital_and_hours_ok(self):
        """A strategy with no skill_tags should still yield a positive score."""
        dummy = Strategy(
            id="test",
            title="Test",
            description="desc",
            steps=[],
            capital_required=0,
            hours_per_week=5,
            skill_tags=set(),
            income_range=(0, 100),
            time_to_income_weeks=1,
        )
        score = dummy.score(user_capital=0, user_hours=10, user_skills=set())
        self.assertGreater(score, 0)


class TestRankStrategies(unittest.TestCase):
    def test_returns_list(self):
        profile = make_profile(skills={"writing"}, capital_level=0, hours_per_week=20)
        ranked = rank_strategies(profile)
        self.assertIsInstance(ranked, list)

    def test_sorted_descending(self):
        profile = make_profile(skills={"writing"}, capital_level=0, hours_per_week=20)
        ranked = rank_strategies(profile)
        scores = [sc for _, sc in ranked]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_zero_capital_excludes_high_capital_strategies(self):
        """With capital=0 no strategy requiring >0 capital should appear."""
        profile = make_profile(capital_level=0, hours_per_week=40, skills=set())
        ranked = rank_strategies(profile)
        for strategy, _ in ranked:
            self.assertEqual(strategy.capital_required, 0)

    def test_writing_skills_surfaces_writing_strategies(self):
        profile = make_profile(skills={"writing", "content", "seo"}, capital_level=0, hours_per_week=20)
        ranked = rank_strategies(profile)
        top_ids = [s.id for s, _ in ranked[:3]]
        writing_ids = {"freelance_writing", "affiliate_marketing", "digital_products"}
        self.assertTrue(
            writing_ids & set(top_ids),
            f"No writing strategy in top 3: {top_ids}",
        )


class TestRenderResults(unittest.TestCase):
    def test_output_is_string(self):
        profile = make_profile(skills={"coding"}, capital_level=1, hours_per_week=15)
        ranked = rank_strategies(profile)
        output = render_results(profile, ranked)
        self.assertIsInstance(output, str)
        self.assertGreater(len(output), 100)

    def test_empty_ranked_shows_no_match_message(self):
        profile = make_profile(skills=set(), capital_level=0, hours_per_week=0)
        output = render_results(profile, [])
        self.assertIn("No matching", output)

    def test_top_strategies_appear_in_output(self):
        profile = make_profile(skills={"writing"}, capital_level=0, hours_per_week=20)
        ranked = rank_strategies(profile)
        output = render_results(profile, ranked)
        self.assertIn(ranked[0][0].title, output)


if __name__ == "__main__":
    unittest.main()

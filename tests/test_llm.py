"""Tests for the LLM module (OpenAI integration) using mocks."""

import json
import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from cash.profiler import UserProfile
from cash import llm


def _make_profile(**kwargs) -> UserProfile:
    defaults = dict(
        skills={"writing", "seo"},
        hours_per_week=20,
        capital_level=0,
        goal_monthly_usd=2000,
        timeframe_months=3,
    )
    defaults.update(kwargs)
    return UserProfile(**defaults)


SAMPLE_STRATEGIES = [
    {
        "title": "Freelance SEO Copywriting",
        "match_percent": 92,
        "description": "Write optimised content for SaaS companies.",
        "income_range_low": 1000,
        "income_range_high": 5000,
        "time_to_income_weeks": 2,
        "hours_per_week": 15,
        "steps": ["Create Upwork profile", "Apply to 10 jobs daily"],
        "meets_income_goal": True,
        "meets_timeframe": True,
        "pro_tip": "Specialise in fintech to double your rate.",
    }
]


class TestIsAvailable(unittest.TestCase):
    def test_false_when_no_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENAI_API_KEY", None)
            self.assertFalse(llm.is_available())

    def test_true_when_key_present(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            self.assertTrue(llm.is_available())


class TestParseResponse(unittest.TestCase):
    def test_parses_valid_json_array(self):
        raw = json.dumps(SAMPLE_STRATEGIES)
        result = llm._parse_response(raw)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Freelance SEO Copywriting")

    def test_returns_none_for_invalid_json(self):
        result = llm._parse_response("not json at all")
        self.assertIsNone(result)

    def test_extracts_array_from_surrounding_text(self):
        raw = 'Here are your strategies: ' + json.dumps(SAMPLE_STRATEGIES) + ' Hope that helps!'
        result = llm._parse_response(raw)
        self.assertIsNotNone(result)

    def test_returns_none_for_empty_array(self):
        result = llm._parse_response("[]")
        self.assertIsNone(result)


class TestGenerateStrategies(unittest.TestCase):
    def test_returns_none_when_openai_not_importable(self):
        """When the openai package is missing, return None gracefully."""
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch.dict(sys.modules, {"openai": None}):
                result = llm.generate_strategies(_make_profile())
                self.assertIsNone(result)

    def test_returns_none_when_no_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENAI_API_KEY", None)
            result = llm.generate_strategies(_make_profile())
            self.assertIsNone(result)

    def test_returns_strategies_on_success(self):
        # Build a minimal mock of the openai response structure
        mock_message = MagicMock()
        mock_message.content = json.dumps(SAMPLE_STRATEGIES)
        mock_choice = MagicMock()
        mock_choice.message = mock_message
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        mock_openai_module = MagicMock()
        mock_openai_module.OpenAI.return_value = mock_client

        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch.dict(sys.modules, {"openai": mock_openai_module}):
                result = llm.generate_strategies(_make_profile())

        self.assertIsNotNone(result)
        self.assertEqual(result[0]["title"], "Freelance SEO Copywriting")

    def test_returns_none_on_api_exception(self):
        mock_client = MagicMock()
        mock_client.chat.completions.create.side_effect = RuntimeError("network error")

        mock_openai_module = MagicMock()
        mock_openai_module.OpenAI.return_value = mock_client

        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch.dict(sys.modules, {"openai": mock_openai_module}):
                result = llm.generate_strategies(_make_profile())

        self.assertIsNone(result)

    def test_handles_object_wrapped_array(self):
        """Model sometimes returns {'strategies': [...]} instead of [...]."""
        wrapped = json.dumps({"strategies": SAMPLE_STRATEGIES})

        mock_message = MagicMock()
        mock_message.content = wrapped
        mock_choice = MagicMock()
        mock_choice.message = mock_message
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]

        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response

        mock_openai_module = MagicMock()
        mock_openai_module.OpenAI.return_value = mock_client

        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch.dict(sys.modules, {"openai": mock_openai_module}):
                result = llm.generate_strategies(_make_profile())

        self.assertIsNotNone(result)
        self.assertEqual(result[0]["title"], "Freelance SEO Copywriting")


class TestBuildUserMessage(unittest.TestCase):
    def test_contains_key_profile_fields(self):
        profile = _make_profile(hours_per_week=12, goal_monthly_usd=3000, timeframe_months=6)
        msg = llm._build_user_message(profile)
        self.assertIn("12", msg)
        self.assertIn("3,000", msg)
        self.assertIn("6 month", msg)


if __name__ == "__main__":
    unittest.main()

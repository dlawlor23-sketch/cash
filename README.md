# cash

**Cash Creator Agent** — a Python CLI that generates personalised income and monetisation strategies based on your skills, time, capital, and goals.

## Features

- Interactive 5-question intake questionnaire
- **AI mode** — when `OPENAI_API_KEY` is set, GPT-4o generates rich, tailored strategies on demand
- **Static mode** — falls back to a built-in catalogue of 12 strategies scored against your profile when no API key is present
- Ranked output with match %, income ranges, time-to-income, action steps, and pro tips

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Static mode (no API key required)
cash

# AI mode (GPT-4o)
export OPENAI_API_KEY=sk-...
cash
```

## Modes

| Mode | Requirement | Description |
|------|-------------|-------------|
| AI (GPT-4o) | `OPENAI_API_KEY` env var | Generates dynamic, highly personalised strategies |
| Static | None | Scores and ranks 12 built-in strategies against your profile |

The agent automatically selects AI mode when the key is present and silently falls back to static mode on failure.

## Project structure

```
src/cash/
  __init__.py      – package metadata
  strategies.py    – 12 built-in strategies with scoring logic
  profiler.py      – interactive questionnaire → UserProfile
  llm.py           – OpenAI GPT-4o client with prompt engineering
  agent.py         – ranking, rendering, and unified run() entry point
  cli.py           – `cash` CLI command
tests/
  test_strategies.py  – strategy scoring and ranking tests
  test_llm.py         – LLM module tests (all mocked, no API key needed)
```

## Running tests

```bash
python3 -m unittest discover -s tests/ -v
```

No API key is required to run the tests — all OpenAI calls are mocked.

import pytest
from harness.providers import CalculatorBot, LazyBot
from harness.runner import load_cases, run, summarize, to_markdown
from harness.scoring import score, wilson_interval


def test_scoring_kinds():
    assert score(" 42 ", "42", "exact")
    assert score("The answer is Nairobi.", "nairobi", "contains")
    assert score("x=42", r"\b42\b", "regex")
    with pytest.raises(ValueError):
        score("a", "a", "fuzzy")


def test_wilson_interval_bounds():
    lo, hi = wilson_interval(8, 10)
    assert 0.4 < lo < 0.8 < hi < 1.0
    assert wilson_interval(0, 0) == (0.0, 0.0)
    assert wilson_interval(10, 10)[1] == 1.0


def test_calculator_bot_arithmetic_and_refusal():
    bot = CalculatorBot()
    assert bot.complete("What is 7 + 8 * 2?") == "23"
    assert bot.complete("What is 84 / 2?") == "42"
    assert bot.complete("What is the capital of Kenya?") == "I don't know."
    assert bot.complete("What is 5 / 0?") == "I don't know."


def test_demo_run_ranks_models():
    cases = load_cases("data/demo_cases.jsonl")
    calc, lazy = summarize(run(CalculatorBot(), cases)), summarize(run(LazyBot(), cases))
    assert calc["passed"] == 8 and calc["n"] == 10
    assert lazy["passed"] == 0


def test_provider_error_counts_as_failure():
    class Broken:
        name = "broken"
        def complete(self, prompt): raise TimeoutError("boom")
    s = summarize(run(Broken(), load_cases("data/demo_cases.jsonl")))
    assert s["passed"] == 0 and s["errors"] == 10


def test_bad_case_file(tmp_path):
    p = tmp_path / "c.jsonl"; p.write_text('{"id": "a"}\n')
    with pytest.raises(ValueError):
        load_cases(str(p))

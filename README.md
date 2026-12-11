# LLM-Eval-Harness

A small framework for comparing language models on your own test cases: it runs each model, scores the answers, and reports accuracy with a confidence interval, latency and errors.

> Built with AI assistance (Claude). Author: Jairus Otana Mulongo.

## Test case format (JSONL)

```json
{"id": "q1", "prompt": "What is 12 + 30?", "expected": "42", "kind": "exact"}
```

`kind` is `exact`, `contains` or `regex` (case-insensitive).

## Providers

- `calculator-bot` and `lazy-bot`: offline **demo** providers so the harness runs without keys. They are not real language models.
- `gemini[:model]` (set `GEMINI_API_KEY`) and `openai[:model]` (set `OPENAI_API_KEY`).

## Run

```bash
pip install -r requirements.txt
python cli.py data/demo_cases.jsonl calculator-bot lazy-bot
python cli.py data/demo_cases.jsonl gemini:gemini-2.0-flash openai:gpt-4o-mini   # needs API keys
pytest
```

Demo output (10 cases, 8 arithmetic and 2 capital-city questions):

| Model | Passed | Accuracy | 95% CI |
|---|---|---|---|
| calculator-bot | 8/10 | 80.0% | 0.49 to 0.94 |
| lazy-bot | 0/10 | 0.0% | 0.00 to 0.28 |

Per-case outputs, latencies and errors are saved to `results.json`.

## Design notes

- Accuracy comes with a 95% Wilson score interval. With 10 cases the interval is wide (0.49 to 0.94 for 8/10), which is a reminder that small test sets cannot separate close models.
- A provider failure (timeout, API error) counts as a failed case and is recorded, so one bad call does not stop a run.

## Limitations

- Scoring is string matching. It cannot judge free-form answers; an LLM-as-judge or human review would be needed for those.
- The demo cases are tiny and easy. They test the harness, not any real model.
- Providers are called one at a time with no retries or rate limiting.
- Live Gemini and OpenAI calls have not been exercised in the tests.

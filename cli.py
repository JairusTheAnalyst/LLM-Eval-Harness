"""Usage: python cli.py data/demo_cases.jsonl calculator-bot lazy-bot gemini:gemini-2.0-flash"""
import json
import sys
from harness.providers import get_provider
from harness.runner import load_cases, run, summarize, to_markdown

cases = load_cases(sys.argv[1])
summaries, details = {}, {}
for spec in sys.argv[2:]:
    p = get_provider(spec)
    res = run(p, cases)
    summaries[p.name], details[p.name] = summarize(res), [r.__dict__ for r in res]
print(to_markdown(summaries))
json.dump(details, open("results.json", "w"), indent=2)
print("Per-case results written to results.json")

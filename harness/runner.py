from __future__ import annotations
import json
import time
from dataclasses import dataclass, asdict
from .scoring import score, wilson_interval


@dataclass
class Result:
    case_id: str
    passed: bool
    output: str
    latency_ms: float
    error: str = ""


def load_cases(path: str) -> list[dict]:
    cases = []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.strip():
            case = json.loads(line)
            for key in ("id", "prompt", "expected", "kind"):
                if key not in case:
                    raise ValueError(f"line {n}: missing '{key}'")
            cases.append(case)
    return cases


def run(provider, cases: list[dict]) -> list[Result]:
    results = []
    for c in cases:
        start = time.perf_counter()
        try:
            out, err = provider.complete(c["prompt"]), ""
        except Exception as e:  # network or API failure counts as a failed case, recorded
            out, err = "", f"{type(e).__name__}: {e}"
        ms = (time.perf_counter() - start) * 1000
        results.append(Result(c["id"], bool(err == "" and score(out, c["expected"], c["kind"])), out, round(ms, 2), err))
    return results


def summarize(results: list[Result]) -> dict:
    n, passed = len(results), sum(r.passed for r in results)
    lo, hi = wilson_interval(passed, n)
    return {"n": n, "passed": passed, "accuracy": round(passed / n, 3) if n else 0.0,
            "ci95": (round(lo, 3), round(hi, 3)),
            "mean_latency_ms": round(sum(r.latency_ms for r in results) / n, 2) if n else 0.0,
            "errors": sum(1 for r in results if r.error)}


def to_markdown(summaries: dict[str, dict]) -> str:
    lines = ["| Model | Passed | Accuracy | 95% CI | Mean latency (ms) | Errors |", "|---|---|---|---|---|---|"]
    for name, s in summaries.items():
        lines.append(f"| {name} | {s['passed']}/{s['n']} | {s['accuracy']:.1%} | {s['ci95'][0]:.2f} to {s['ci95'][1]:.2f} | {s['mean_latency_ms']} | {s['errors']} |")
    return "\n".join(lines) + "\n"

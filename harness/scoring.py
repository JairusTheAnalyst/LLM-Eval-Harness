from __future__ import annotations
import math
import re


def score(output: str, expected: str, kind: str) -> bool:
    out = output.strip().lower()
    exp = expected.strip().lower()
    if kind == "exact":
        return out == exp
    if kind == "contains":
        return exp in out
    if kind == "regex":
        return re.search(expected, output, flags=re.I) is not None
    raise ValueError(f"Unknown scoring kind: {kind}")


def wilson_interval(passed: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion."""
    if n == 0:
        return (0.0, 0.0)
    p = passed / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))

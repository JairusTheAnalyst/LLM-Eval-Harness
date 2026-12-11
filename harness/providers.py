"""Model providers. `calculator-bot` and `lazy-bot` are offline demo providers; gemini/openai need API keys."""
from __future__ import annotations
import ast
import json
import operator
import os
import re
import urllib.request

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _safe_eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    raise ValueError("unsupported expression")


class CalculatorBot:
    """Demo provider: solves 'What is A op B?' questions exactly, and knows nothing else."""
    name = "calculator-bot"

    def complete(self, prompt: str) -> str:
        m = re.search(r"what is ([\d\s+\-*/.()]+)\?", prompt.lower())
        if not m:
            return "I don't know."
        try:
            result = _safe_eval(ast.parse(m.group(1).strip(), mode="eval").body)
        except (ValueError, SyntaxError, ZeroDivisionError):
            return "I don't know."
        return str(int(result)) if float(result).is_integer() else str(round(result, 4))


class LazyBot:
    """Demo provider: always declines."""
    name = "lazy-bot"

    def complete(self, prompt: str) -> str:
        return "I don't know."


def _post(url, payload, headers):
    req = urllib.request.Request(url, json.dumps(payload).encode(), headers, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


class Gemini:
    def __init__(self, model="gemini-2.0-flash"):
        self.model, self.key, self.name = model, os.environ["GEMINI_API_KEY"], f"gemini:{model}"

    def complete(self, prompt):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.key}"
        out = _post(url, {"contents": [{"parts": [{"text": prompt}]}]}, {"Content-Type": "application/json"})
        return out["candidates"][0]["content"]["parts"][0]["text"]


class OpenAI:
    def __init__(self, model="gpt-4o-mini"):
        self.model, self.key, self.name = model, os.environ["OPENAI_API_KEY"], f"openai:{model}"

    def complete(self, prompt):
        out = _post("https://api.openai.com/v1/chat/completions",
                    {"model": self.model, "messages": [{"role": "user", "content": prompt}]},
                    {"Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
        return out["choices"][0]["message"]["content"]


def get_provider(spec: str):
    kind, _, model = spec.partition(":")
    table = {"calculator-bot": CalculatorBot, "lazy-bot": LazyBot, "gemini": Gemini, "openai": OpenAI}
    return table[kind](model) if model else table[kind]()

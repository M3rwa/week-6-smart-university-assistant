"""API usage tracking: count input and output tokens, estimate the cost,
and keep a log file of every request."""

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Price in USD per 1 million tokens
PRICES = {
    "gpt-6-luna": {"input": 0.20, "output": 1.00},
}

LOG_FILE = Path("usage_log.csv")
LOG_COLUMNS = ["time", "question", "api_calls", "input_tokens", "output_tokens", "cost_usd"]


def estimate_cost(model, input_tokens, output_tokens):
    """Cost in USD, or None if the model has no price in PRICES."""
    price = PRICES.get(model)
    if not price:
        return None
    return input_tokens / 1_000_000 * price["input"] + output_tokens / 1_000_000 * price["output"]


@dataclass
class UsageTracker:
    api_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0

    def add(self, input_tokens, output_tokens):
        self.api_calls += 1
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens

    def cost(self, model):
        return estimate_cost(model, self.input_tokens, self.output_tokens)


def log_usage(question, usage, model):
    """Append one row per question to usage_log.csv."""
    new_file = not LOG_FILE.exists()
    with LOG_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(LOG_COLUMNS)
        cost = usage.cost(model)
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            question,
            usage.api_calls,
            usage.input_tokens,
            usage.output_tokens,
            f"{cost:.6f}" if cost is not None else "",
        ])


def read_log():
    if not LOG_FILE.exists():
        return []
    with LOG_FILE.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

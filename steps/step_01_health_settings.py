"""Step 1: Health, account, plan, usage, billing, and settings endpoints."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 1: Health, Account, Usage & Settings ===")
    endpoints = [
        ("GET", "/v1/health"),
        ("GET", "/v1/plan"),
        ("GET", "/v1/usage"),
        ("GET", "/v1/projects"),
        ("GET", "/v1/api-keys"),
        ("GET", "/v1/settings/memory"),
        ("GET", "/v1/settings/llm"),
        ("GET", "/v1/billing/transactions"),
        ("GET", "/v1/billing/auto-top-up"),
        ("GET", "/v1/activity"),
        ("GET", "/v1/requests?limit=5"),
        ("GET", "/v1/requests/stats"),
    ]
    for method, path in endpoints:
        code, res = ctx.client.request(method, path)
        ctx.check(f"{method} {path}", code, 200, res)


if __name__ == "__main__":
    run_standalone(run)

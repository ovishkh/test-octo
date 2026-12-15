"""Step 5: Search, memories, and signal query endpoints."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 5: Search, Memories & Signal Queries ===")
    c, r = ctx.client.request("GET", "/v1/memories")
    ctx.check("GET /v1/memories", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/signals?limit=10")
    ctx.check("GET /v1/signals", c, 200, r)

    c, r = ctx.client.request("POST", "/v1/search/reindex", {})
    ctx.check("POST /v1/search/reindex", c, (200, 202), r)

    c, r = ctx.client.request(
        "POST", "/v1/search", {"query": "Enterprise onboarding", "limit": 10}
    )
    ctx.check("POST /v1/search", c, 200, r)


if __name__ == "__main__":
    run_standalone(run)

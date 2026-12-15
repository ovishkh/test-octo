"""Step 6: Connectors, connections, AI mapping suggestions, dead letters, and writeback."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 6: Connectors, Connections, Dead Letters & Writeback ===")
    c, r = ctx.client.request("GET", "/v1/connectors")
    ctx.check("GET /v1/connectors", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/connections")
    ctx.check("GET /v1/connections", c, 200, r)

    c, r = ctx.client.request(
        "POST",
        "/v1/connections/suggest-mapping",
        {
            "provider_hint": "zendesk",
            "entity_hint": "customer",
            "sample_payload": {
                "ticket_id": 1234,
                "requester": {"email": "user@example.com", "name": "Test User"},
                "comment": {"body": "Need help with my invoice"},
                "created_at": "2026-12-15T10:00:00Z",
            },
        },
    )
    ctx.check("POST /v1/connections/suggest-mapping", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/dead-letters")
    ctx.check("GET /v1/dead-letters", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/writeback/rules")
    ctx.check("GET /v1/writeback/rules", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/writeback/attempts")
    ctx.check("GET /v1/writeback/attempts", c, 200, r)


if __name__ == "__main__":
    run_standalone(run)

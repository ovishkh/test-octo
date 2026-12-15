"""Step 3: Sample events, single/batch event ingestion, and file uploads."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 3: Events, Batch & File Ingestion ===")
    c, r = ctx.client.request(
        "POST",
        "/v1/playground/sample-events",
        {"count": 2, "entity_type": "customer", "source": "email", "scenario": "billing"},
    )
    ctx.check("POST /v1/playground/sample-events", c, 200, r)

    alice_ext = f"alice_{ctx.run_id}"
    bob_ext = f"bob_{ctx.run_id}"
    ctx.state["alice_ext"] = alice_ext
    ctx.state["bob_ext"] = bob_ext

    c, r = ctx.client.request(
        "POST",
        "/v1/events",
        {
            "source": "support_chat",
            "source_event_id": f"ev_alice_1_{ctx.run_id}",
            "entity_ref": {
                "type": "customer",
                "external_id": alice_ext,
                "alt_ids": [{"kind": "email", "value": f"{alice_ext}@example.com"}],
            },
            "occurred_at": "2026-12-15T10:00:00Z",
            "direction": "inbound",
            "content": "I am on the Pro plan (9/10 satisfaction), but I have an open billing issue on invoice #1042.",
        },
    )
    if ctx.check("POST /v1/events (alice)", c, (200, 201), r):
        ctx.state["alice_id"] = r["entity_id"]
        ctx.created_entity_ids.append(r["entity_id"])

    c, r = ctx.client.request(
        "POST",
        "/v1/events/batch",
        {
            "events": [
                {
                    "source": "support_chat",
                    "source_event_id": f"ev_alice_2_{ctx.run_id}",
                    "entity_ref": {"type": "customer", "external_id": alice_ext},
                    "occurred_at": "2026-12-15T11:00:00Z",
                    "direction": "inbound",
                    "content": "Billing issue resolved! Upgraded to Enterprise plan. 10/10 satisfaction.",
                },
                {
                    "source": "email",
                    "source_event_id": f"ev_bob_1_{ctx.run_id}",
                    "entity_ref": {"type": "customer", "external_id": bob_ext},
                    "occurred_at": "2026-12-15T11:15:00Z",
                    "direction": "inbound",
                    "content": "Evaluating the Free plan, 6/10 so far, no open issues.",
                },
            ]
        },
    )
    ctx.check("POST /v1/events/batch", c, 200, r)

    c, r = ctx.client.upload_file(
        "/v1/files",
        {
            "entity_external_id": alice_ext,
            "entity_type": "customer",
            "title": "Onboarding Note",
        },
        "onboarding_note.txt",
        b"Account Note: Enterprise onboarding call scheduled for Friday.",
    )
    ctx.check("POST /v1/files", c, (200, 201), r)

    c, r = ctx.client.request("GET", "/v1/events?limit=10")
    ctx.check("GET /v1/events", c, 200, r)


if __name__ == "__main__":
    run_standalone(run)

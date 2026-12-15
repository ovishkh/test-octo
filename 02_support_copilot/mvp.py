#!/usr/bin/env python3
"""
Use Case 2 MVP: Customer Support & Triage Copilot
Tracks an open billing issue until resolved, plus sentiment, and builds
support-reply context.

Run: python3 use_cases/02_support_copilot/mvp.py
"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Support Copilot MVP")
    parser.add_argument("--no-cleanup", action="store_true")
    args = parser.parse_args()

    client = OctoClient.from_env()
    run_id = uuid.uuid4().hex[:6]
    cust_ext = f"sup_cust_{run_id}"
    issue_key = f"open_ticket_{run_id}"

    print(f"=== Support Copilot MVP (run={run_id}) ===")

    # 1. Define open_until_resolved issue signal
    c, _ = client.request(
        "POST",
        "/v1/signal-schemas",
        {
            "key": issue_key,
            "level": "entity",
            "type": "boolean",
            "class": "open_until_resolved",
            "description": "Whether the customer has an unresolved billing or product issue",
            "resolved_value": "false",
        },
    )
    print(f"1. Create issue schema ({issue_key}): HTTP {c}")

    # 2. Ingest initial complaint + agent resolution
    c, r = client.request(
        "POST",
        "/v1/events",
        {
            "source": "support_chat",
            "source_event_id": f"ticket_open_{run_id}",
            "entity_ref": {"type": "customer", "external_id": cust_ext},
            "occurred_at": "2026-12-15T10:00:00Z",
            "direction": "inbound",
            "content": "I was charged twice on invoice #8821. Please refund the duplicate charge!",
        },
    )
    entity_id = r["entity_id"]
    print(f"2. Complaint ingested -> entity_id={entity_id} (HTTP {c})")

    c, _ = client.request(
        "POST",
        "/v1/events",
        {
            "source": "support_chat",
            "source_event_id": f"ticket_reply_{run_id}",
            "entity_ref": {"type": "customer", "external_id": cust_ext},
            "occurred_at": "2026-12-15T10:20:00Z",
            "direction": "outbound",
            "content": "Refunded the duplicate charge on invoice #8821. Issue is resolved.",
        },
    )
    print(f"3. Resolution ingested: HTTP {c}")

    # 3. Fetch copilot context & signal history
    c, ctx = client.request("GET", f"/v1/entities/{entity_id}/context?task=support_reply")
    print(f"4. Copilot context (HTTP {c}):")
    print(json.dumps(ctx, indent=2)[:500])

    if not args.no_cleanup:
        c1, _ = client.request("DELETE", f"/v1/entities/{entity_id}")
        c2, _ = client.request("DELETE", f"/v1/signal-schemas/{issue_key}")
        print(f"5. Cleanup -> entity={c1}, schema={c2}")


if __name__ == "__main__":
    main()

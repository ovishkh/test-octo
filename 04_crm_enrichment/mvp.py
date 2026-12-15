#!/usr/bin/env python3
"""
Use Case 4 MVP: Sales & CRM Memory / Enrichment
Uses AI mapping to normalize a CRM webhook payload, merges duplicate lead
records, and searches across CRM memory.

Run: python3 use_cases/04_crm_enrichment/mvp.py
"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


def main() -> None:
    parser = argparse.ArgumentParser(description="CRM Enrichment MVP")
    parser.add_argument("--no-cleanup", action="store_true")
    args = parser.parse_args()

    client = OctoClient.from_env()
    run_id = uuid.uuid4().hex[:6]

    print(f"=== CRM Enrichment MVP (run={run_id}) ===")

    # 1. Suggest mapping for a CRM webhook payload
    c, mapping = client.request(
        "POST",
        "/v1/connections/suggest-mapping",
        {
            "provider_hint": "hubspot",
            "entity_hint": "lead",
            "sample_payload": {
                "deal_id": "deal_901",
                "contact_email": "vp@acme.io",
                "note": "Interested in annual Enterprise contract for 200 seats.",
                "updated_at": "2026-12-15T12:00:00Z",
            },
        },
    )
    print(f"1. AI webhook mapping (HTTP {c}): {json.dumps(mapping)[:220]}")

    # 2. Ingest two duplicate lead events and merge them
    _, r1 = client.request(
        "POST",
        "/v1/events",
        {
            "source": "hubspot",
            "source_event_id": f"lead_a_{run_id}",
            "entity_ref": {"type": "lead", "external_id": f"lead_primary_{run_id}"},
            "occurred_at": "2026-12-15T12:00:00Z",
            "content": "Requested pricing for 200 Enterprise seats.",
        },
    )
    _, r2 = client.request(
        "POST",
        "/v1/events",
        {
            "source": "webinar",
            "source_event_id": f"lead_b_{run_id}",
            "entity_ref": {"type": "lead", "external_id": f"lead_dup_{run_id}"},
            "occurred_at": "2026-12-15T12:05:00Z",
            "content": "Attended Q4 security webinar.",
        },
    )
    primary_id, dup_id = r1["entity_id"], r2["entity_id"]
    c, merged = client.request(
        "POST", f"/v1/entities/{primary_id}/merge", {"source_entity_id": dup_id}
    )
    print(f"2. Merged duplicate lead (HTTP {c}): {json.dumps(merged)}")

    # 3. Search CRM memory
    c, results = client.request("POST", "/v1/search", {"query": "Enterprise seats", "limit": 5})
    print(f"3. Search results (HTTP {c}): {json.dumps(results)}")

    if not args.no_cleanup:
        c1, _ = client.request("DELETE", f"/v1/entities/{primary_id}")
        print(f"4. Cleanup -> entity={c1}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Use Case 3 MVP: SaaS Retention, Churn & Account Health
Defines a satisfaction signal + weighted health derivation, ingests feedback,
and queries entity health derivations.

Run: python3 use_cases/03_saas_churn_health/mvp.py
"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


def main() -> None:
    parser = argparse.ArgumentParser(description="SaaS Churn & Health MVP")
    parser.add_argument("--no-cleanup", action="store_true")
    args = parser.parse_args()

    client = OctoClient.from_env()
    run_id = uuid.uuid4().hex[:6]
    nps_key = f"nps_{run_id}"
    deriv_key = f"health_{run_id}"
    acct_ext = f"acct_{run_id}"

    print(f"=== SaaS Churn & Health MVP (run={run_id}) ===")

    # 1. Create numeric satisfaction signal + health derivation
    c, _ = client.request(
        "POST",
        "/v1/signal-schemas",
        {
            "key": nps_key,
            "level": "entity",
            "type": "number",
            "class": "volatile",
            "description": "Account satisfaction score from 1 to 10",
            "range": {"min": 1, "max": 10},
        },
    )
    print(f"1. Create signal ({nps_key}): HTTP {c}")

    c, _ = client.request(
        "POST",
        "/v1/derivations",
        {
            "key": deriv_key,
            "output": "score",
            "components": [{"key": nps_key, "weight": 1.0}],
        },
    )
    print(f"2. Create derivation ({deriv_key}): HTTP {c}")

    # 2. Ingest feedback event
    c, r = client.request(
        "POST",
        "/v1/events",
        {
            "source": "email",
            "source_event_id": f"qbr_{run_id}",
            "entity_ref": {"type": "account", "external_id": acct_ext},
            "occurred_at": "2026-12-15T11:00:00Z",
            "content": "We are considering cancelling unless SSO latency improves. Rating 3/10.",
        },
    )
    entity_id = r["entity_id"]
    print(f"3. Feedback ingested -> entity_id={entity_id} (HTTP {c})")

    # 3. Query derivations & signals
    c, derivs = client.request("GET", f"/v1/entities/{entity_id}/derivations")
    print(f"4. Entity derivations (HTTP {c}): {json.dumps(derivs)}")

    if not args.no_cleanup:
        c1, _ = client.request("DELETE", f"/v1/entities/{entity_id}")
        c2, _ = client.request("DELETE", f"/v1/signal-schemas/{nps_key}")
        print(f"5. Cleanup -> entity={c1}, schema={c2}")


if __name__ == "__main__":
    main()

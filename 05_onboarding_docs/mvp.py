#!/usr/bin/env python3
"""
Use Case 5 MVP: Document-Backed Onboarding & Account Management
Combines an uploaded onboarding document with a kickoff call event and
retrieves unified account-handoff context.

Note: Entities with uploaded files currently hit an Octo backend 500 on DELETE;
cleanup is attempted best-effort.

Run: python3 use_cases/05_onboarding_docs/mvp.py
"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Onboarding Docs MVP")
    parser.add_argument("--no-cleanup", action="store_true")
    args = parser.parse_args()

    client = OctoClient.from_env()
    run_id = uuid.uuid4().hex[:6]
    acct_ext = f"onboard_{run_id}"

    print(f"=== Onboarding Docs MVP (run={run_id}) ===")

    # 1. Upload onboarding brief
    c, file_res = client.upload_file(
        "/v1/files",
        {"entity_external_id": acct_ext, "entity_type": "customer", "title": "SOW Brief"},
        "sow_brief.txt",
        b"Customer signed 12-month Enterprise SOW. Go-live target: Jan 15. SSO required.",
    )
    entity_id = file_res["entity_id"]
    print(f"1. Uploaded SOW brief -> entity_id={entity_id} (HTTP {c})")

    # 2. Ingest kickoff call event
    c, _ = client.request(
        "POST",
        "/v1/events",
        {
            "source": "zoom_transcript",
            "source_event_id": f"kickoff_{run_id}",
            "entity_ref": {"type": "customer", "external_id": acct_ext},
            "occurred_at": "2026-12-15T13:00:00Z",
            "content": "Kickoff complete. Security team requested Okta SAML metadata by Wednesday.",
        },
    )
    print(f"2. Kickoff event ingested: HTTP {c}")

    # 3. Retrieve unified handoff context
    c, ctx = client.request("GET", f"/v1/entities/{entity_id}/context?task=account_handoff")
    print(f"3. Unified handoff context (HTTP {c}):")
    print(json.dumps(ctx, indent=2)[:500])

    if not args.no_cleanup:
        c1, r1 = client.request("DELETE", f"/v1/entities/{entity_id}")
        print(f"4. Cleanup (best-effort) -> entity={c1} {json.dumps(r1)[:120]}")


if __name__ == "__main__":
    main()

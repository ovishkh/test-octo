#!/usr/bin/env python3
"""
Interactive Bangla/English Voice Agent Memory Demo (Octo).

Simulates repeated phone calls from a caller:
1. Identifies the caller by phone number (alt_id).
2. Recalls existing Octo context before answering.
3. Sends your Bangla or English transcript into Octo as a new voice_call event.

Run:
  python3 01_voice_assistant/interactive_demo.py
"""

import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


def find_entity_by_external_id(client: OctoClient, external_id: str) -> str | None:
    code, res = client.request("GET", "/v1/entities")
    if code != 200 or not isinstance(res, dict):
        return None
    for ent in res.get("entities", []):
        if ent.get("external_id") == external_id:
            return ent.get("id")
    return None


def main() -> None:
    client = OctoClient.from_env()
    print("=== Interactive Bangla/English Voice Agent Demo ===")
    phone = input("Caller phone [default: +8801700000001]: ").strip() or "+8801700000001"
    external_id = f"phone_{phone.lstrip('+')}"
    entity_id = find_entity_by_external_id(client, external_id)

    while True:
        if entity_id:
            code, ctx = client.request(
                "GET", f"/v1/entities/{entity_id}/context?task=voice_greeting"
            )
            if code == 200 and isinstance(ctx, dict):
                print("\n--- Octo Context Before Answering ---")
                print("Summary:", json.dumps(ctx.get("summary"), ensure_ascii=False))
                print("Signals:", json.dumps(ctx.get("signals"), ensure_ascii=False))
                print("Recent events:", len(ctx.get("recent_events", [])))
        else:
            print("\n--- New Caller (no prior Octo memory yet) ---")

        try:
            text = input("\nCaller says (Bangla/English, or 'quit'): ").strip()
        except EOFError:
            break

        if not text or text.lower() in ("quit", "exit", "q"):
            break

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        code, res = client.request(
            "POST",
            "/v1/events",
            {
                "source": "voice_call",
                "source_event_id": f"call_{uuid.uuid4().hex[:10]}",
                "entity_ref": {
                    "type": "caller",
                    "external_id": external_id,
                    "alt_ids": [{"kind": "phone", "value": phone}],
                },
                "occurred_at": now,
                "direction": "inbound",
                "content": text,
            },
        )
        if code in (200, 201) and isinstance(res, dict):
            entity_id = res["entity_id"]
            print(f"Saved -> entity_id={entity_id}, event_id={res['id']}")
        else:
            print(f"Error (HTTP {code}): {res}")

    print("\nSession ended.")


if __name__ == "__main__":
    main()

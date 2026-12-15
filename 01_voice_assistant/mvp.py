#!/usr/bin/env python3
"""
Use Case 1 MVP: AI Voice & Phone Assistant
Simulates two phone calls from the same caller and recalls task-ready context
before the second call begins.

Run: python3 use_cases/01_voice_assistant/mvp.py
"""

import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from octo_client import OctoClient


SAMPLE_CALLS = {
    "en": {
        "phone_prefix": "+155501",
        "content": "Hi, this is Maya. I want to reschedule my dental cleaning to Thursday afternoon.",
    },
    "bn": {
        "phone_prefix": "+8801700",
        "content": "হ্যালো, আমি মায়া বলছি। বৃহস্পতিবার বিকেলে আমার ডেন্টাল অ্যাপয়েন্টমেন্ট রিশিডিউল করতে চাই।",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Voice Assistant MVP")
    parser.add_argument("--lang", choices=["en", "bn"], default="en", help="Call transcript language (en or bn)")
    parser.add_argument("--no-cleanup", action="store_true")
    args = parser.parse_args()

    client = OctoClient.from_env()
    run_id = uuid.uuid4().hex[:6]
    caller_ext = f"caller_{args.lang}_{run_id}"
    sample = SAMPLE_CALLS[args.lang]
    phone = f"{sample['phone_prefix']}{run_id[:4]}"
    schema_key = f"voice_intent_{run_id}"

    print(f"=== Voice Assistant MVP (lang={args.lang}, run={run_id}) ===")

    # 1. Define a voice-call signal
    c, r = client.request(
        "POST",
        "/v1/signal-schemas",
        {
            "key": schema_key,
            "level": "entity",
            "type": "text",
            "class": "open_until_resolved",
            "description": "What the caller is currently trying to schedule or resolve",
            "resolved_value": "completed",
        },
    )
    print(f"1. Create signal schema ({schema_key}): HTTP {c}")

    # 2. Call #1 arrives
    c, r = client.request(
        "POST",
        "/v1/events",
        {
            "source": "voice_call",
            "source_event_id": f"call_1_{run_id}",
            "entity_ref": {
                "type": "caller",
                "external_id": caller_ext,
                "alt_ids": [{"kind": "phone", "value": phone}],
            },
            "occurred_at": "2026-12-15T09:00:00Z",
            "direction": "inbound",
            "content": sample["content"],
        },
    )
    entity_id = r["entity_id"]
    print(f"2. Call #1 ingested -> entity_id={entity_id} (HTTP {c})")

    # 3. Call #2 arrives: recall context immediately for the voice agent prompt
    c, ctx = client.request("GET", f"/v1/entities/{entity_id}/context?task=voice_greeting")
    print(f"3. Recall context for Call #2 (HTTP {c}):")
    print(json.dumps(ctx, indent=2, ensure_ascii=False)[:500])

    if not args.no_cleanup:
        c1, _ = client.request("DELETE", f"/v1/entities/{entity_id}")
        c2, _ = client.request("DELETE", f"/v1/signal-schemas/{schema_key}")
        print(f"4. Cleanup -> entity={c1}, schema={c2}")


if __name__ == "__main__":
    main()

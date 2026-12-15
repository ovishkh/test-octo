"""Step 4: Entity inspection, signals, overrides, context windows, merge, and split."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def _ensure_entities(ctx: StepContext) -> None:
    if "alice_id" in ctx.state and "bob_id" in ctx.state:
        return
    c, ents = ctx.client.request("GET", "/v1/entities")
    if c == 200 and isinstance(ents, dict):
        entities = ents.get("entities", [])
        for e in entities:
            if e.get("external_id") == ctx.state.get("alice_ext"):
                ctx.state["alice_id"] = e["id"]
            elif e.get("external_id") == ctx.state.get("bob_ext"):
                ctx.state["bob_id"] = e["id"]
        if "alice_id" not in ctx.state and entities:
            ctx.state["alice_id"] = entities[0]["id"]


def run(ctx: StepContext) -> None:
    print("\n=== Step 4: Entity Context, Signals, Override, Merge & Split ===")
    _ensure_entities(ctx)
    alice_id = ctx.state.get("alice_id")
    bob_id = ctx.state.get("bob_id")

    if alice_id:
        for label, path in [
            ("GET entity", f"/v1/entities/{alice_id}"),
            ("GET signals", f"/v1/entities/{alice_id}/signals"),
            ("GET signals/history", f"/v1/entities/{alice_id}/signals/history"),
            ("GET context", f"/v1/entities/{alice_id}/context?task=support_reply"),
            ("GET derivations", f"/v1/entities/{alice_id}/derivations"),
        ]:
            c, r = ctx.client.request("GET", path)
            ctx.check(label, c, 200, r)

        c, r = ctx.client.request(
            "POST",
            f"/v1/entities/{alice_id}/context-windows",
            {"task": "billing_review", "event_limit": 5},
        )
        if ctx.check("POST context-windows", c, (200, 201, 202), r) and isinstance(r, dict) and r.get("id"):
            c2, r2 = ctx.client.request(
                "GET", f"/v1/entities/{alice_id}/context-windows/{r['id']}"
            )
            ctx.check("GET context-window job", c2, 200, r2)

    tier_key = ctx.state.get("tier_key")
    if bob_id and tier_key:
        ctx.created_entity_ids.append(bob_id)
        c, r = ctx.client.request(
            "PUT",
            f"/v1/entities/{bob_id}/signals/{tier_key}",
            {"value": "pro", "reason": "manual test override"},
        )
        ctx.check("PUT signal override", c, 200, r)

    # Merge & Split using dedicated temporary entities
    _, r_dst = ctx.client.request(
        "POST",
        "/v1/events",
        {
            "source": "email",
            "source_event_id": f"merge_dst_{ctx.run_id}",
            "entity_ref": {"type": "customer", "external_id": f"merge_dst_{ctx.run_id}"},
            "occurred_at": "2026-12-15T12:00:00Z",
            "content": "Primary account",
        },
    )
    _, r_src = ctx.client.request(
        "POST",
        "/v1/events",
        {
            "source": "email",
            "source_event_id": f"merge_src_{ctx.run_id}",
            "entity_ref": {"type": "customer", "external_id": f"merge_src_{ctx.run_id}"},
            "occurred_at": "2026-12-15T12:01:00Z",
            "content": "Duplicate account",
        },
    )
    dst_id = r_dst["entity_id"]
    src_id = r_src["entity_id"]
    src_ev_id = r_src["id"]
    ctx.created_entity_ids.append(dst_id)

    c, rm = ctx.client.request(
        "POST", f"/v1/entities/{dst_id}/merge", {"source_entity_id": src_id}
    )
    ctx.check("POST /v1/entities/{id}/merge", c, 200, rm)

    c, rs = ctx.client.request(
        "POST",
        f"/v1/entities/{dst_id}/split",
        {"new_external_id": f"split_out_{ctx.run_id}", "event_ids": [src_ev_id]},
    )
    if ctx.check("POST /v1/entities/{id}/split", c, 200, rs) and isinstance(rs, dict) and rs.get("new_entity_id"):
        ctx.created_entity_ids.append(rs["new_entity_id"])


if __name__ == "__main__":
    run_standalone(run)

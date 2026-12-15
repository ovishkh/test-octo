"""Step 2: Signal schema authoring, versioning, and derivations."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 2: Signal Schemas & Derivations ===")
    code, res = ctx.client.request(
        "POST",
        "/v1/signal-schemas/suggest",
        {
            "description": "Track whether a customer is considering cancelling",
            "mode": "draft",
            "use_case": "saas_retention",
        },
    )
    ctx.check("POST /v1/signal-schemas/suggest", code, 200, res)

    tier_key = f"tier_{ctx.run_id}"
    sat_key = f"sat_{ctx.run_id}"
    issue_key = f"issue_{ctx.run_id}"
    ctx.state["tier_key"] = tier_key
    ctx.state["sat_key"] = sat_key

    schemas = [
        {
            "key": tier_key,
            "level": "entity",
            "type": "enum",
            "class": "stable",
            "description": "Customer subscription tier",
            "values": [
                {"name": "free", "definition": "Free tier"},
                {"name": "pro", "definition": "Pro tier"},
                {"name": "enterprise", "definition": "Enterprise tier"},
            ],
        },
        {
            "key": sat_key,
            "level": "entity",
            "type": "number",
            "class": "volatile",
            "description": "Customer satisfaction score 1-10",
            "range": {"min": 1, "max": 10},
        },
        {
            "key": issue_key,
            "level": "entity",
            "type": "boolean",
            "class": "open_until_resolved",
            "description": "Unresolved billing or support issue",
            "resolved_value": "false",
        },
    ]
    for schema in schemas:
        c, r = ctx.client.request("POST", "/v1/signal-schemas", schema)
        if ctx.check(f"POST /v1/signal-schemas ({schema['key']})", c, (200, 201), r):
            ctx.created_schema_keys.append(schema["key"])

    patched = dict(schemas[0])
    patched["description"] = "Customer subscription tier (v2)"
    patched["values"] = schemas[0]["values"] + [
        {"name": "team", "definition": "Team tier"}
    ]
    c, r = ctx.client.request("PATCH", f"/v1/signal-schemas/{tier_key}", patched)
    ctx.check(f"PATCH /v1/signal-schemas/{tier_key}", c, (200, 201), r)

    c, r = ctx.client.request("GET", f"/v1/signal-schemas/{tier_key}/versions")
    ctx.check(f"GET /v1/signal-schemas/{tier_key}/versions", c, 200, r)

    deriv_key = f"health_{ctx.run_id}"
    c, r = ctx.client.request(
        "POST",
        "/v1/derivations",
        {
            "key": deriv_key,
            "output": "score",
            "components": [{"key": sat_key, "weight": 1.0}],
        },
    )
    ctx.check(f"POST /v1/derivations ({deriv_key})", c, (200, 201), r)

    c, r = ctx.client.request("GET", "/v1/signal-schemas")
    ctx.check("GET /v1/signal-schemas", c, 200, r)

    c, r = ctx.client.request("GET", "/v1/derivations")
    ctx.check("GET /v1/derivations", c, 200, r)


if __name__ == "__main__":
    run_standalone(run)

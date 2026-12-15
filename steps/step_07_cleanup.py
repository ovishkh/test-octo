"""Step 7: Clean up test entities and signal schemas created during the run."""

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from octo_client import StepContext, run_standalone


def run(ctx: StepContext) -> None:
    print("\n=== Step 7: Cleanup Test Resources ===")
    if not ctx.created_entity_ids and not ctx.created_schema_keys:
        print("  (No resources tracked in this context)")
        return

    for eid in dict.fromkeys(ctx.created_entity_ids):
        c, r = ctx.client.request("DELETE", f"/v1/entities/{eid}")
        ctx.check(f"DELETE /v1/entities/{eid}", c, (200, 204, 404), r)

    for key in dict.fromkeys(ctx.created_schema_keys):
        c, r = ctx.client.request("DELETE", f"/v1/signal-schemas/{key}")
        ctx.check(f"DELETE /v1/signal-schemas/{key}", c, (200, 204, 404), r)


if __name__ == "__main__":
    run_standalone(run)

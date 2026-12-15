#!/usr/bin/env python3
"""Run all Octo API test steps (or a single step via --step)."""

import argparse
import sys

from octo_client import OctoClient, StepContext
from steps import (
    step_01_health_settings,
    step_02_schemas_derivations,
    step_03_events_files,
    step_04_entities_context,
    step_05_search_memories,
    step_06_connectors_writeback,
    step_07_cleanup,
)

STEPS = {
    "1": step_01_health_settings.run,
    "2": step_02_schemas_derivations.run,
    "3": step_03_events_files.run,
    "4": step_04_entities_context.run,
    "5": step_05_search_memories.run,
    "6": step_06_connectors_writeback.run,
    "7": step_07_cleanup.run,
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Octo API step-by-step test runner")
    parser.add_argument("--step", default="all", help="Step number (1-7) or 'all'")
    parser.add_argument(
        "--no-cleanup",
        action="store_true",
        help="Skip step 7 cleanup when running all steps",
    )
    args = parser.parse_args()

    client = OctoClient.from_env()
    ctx = StepContext(client)

    if args.step == "all":
        for key in ("1", "2", "3", "4", "5", "6"):
            STEPS[key](ctx)
        if not args.no_cleanup:
            STEPS["7"](ctx)
    elif args.step in STEPS:
        STEPS[args.step](ctx)
    else:
        print(f"Unknown step: {args.step}. Choose 1-7 or 'all'.", file=sys.stderr)
        sys.exit(2)

    print(f"\nSummary: {ctx.passed} passed, {ctx.failed} failed")
    sys.exit(1 if ctx.failed else 0)


if __name__ == "__main__":
    main()

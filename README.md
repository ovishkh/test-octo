# Octo API Test Suite

Step-by-step, zero-dependency Python test suite for the [Octo API](https://octo.levit8.dev/docs).

## Repository Structure

```text
.
├── .env.example                      # Environment variable template
├── .env                              # Local API key & base URL (gitignored)
├── .gitignore                        # Ignores .env, __pycache__, .venv
├── octo_client.py                    # Shared OctoClient, .env loader, and StepContext
├── run_all.py                        # Runs all steps sequentially (or --step N)
├── docs/                             # Detailed capability, gap & roadmap docs
│   ├── README.md
│   ├── services-and-capabilities.md
│   ├── gaps-and-missing.md
│   └── recommendations.md
├── 01_voice_assistant/mvp.py         # MVP: AI Voice & Phone Assistant
├── 02_support_copilot/mvp.py         # MVP: Customer Support & Triage Copilot
├── 03_saas_churn_health/mvp.py       # MVP: SaaS Retention & Account Health
├── 04_crm_enrichment/mvp.py          # MVP: Sales & CRM Memory / Enrichment
├── 05_onboarding_docs/mvp.py         # MVP: Document-Backed Onboarding
└── steps/
    ├── step_01_health_settings.py    # Health, plan, usage, billing, settings, activity
    ├── step_02_schemas_derivations.py# Signal schema suggest/create/patch/versions & derivations
    ├── step_03_events_files.py       # Playground sample events, single/batch events & file upload
    ├── step_04_entities_context.py   # Entity inspect, signals, override, context, windows, merge/split
    ├── step_05_search_memories.py    # Memories, signal queries, semantic search & reindex
    ├── step_06_connectors_writeback.py# Connectors, connections, AI mapping, dead letters, writeback
    └── step_07_cleanup.py            # Deletes test entities and signal schemas created in the run
```

## Setup

1. Copy `.env.example` to `.env` and set your `OCTO_API_KEY`:

```bash
cp .env.example .env
```

2. `.env` format:

```dotenv
OCTO_API_KEY=octo_sk_your_key_here
OCTO_BASE_URL=https://api-octo.levit8.dev
```

## Running Tests

Run the full suite (with automatic cleanup at the end):

```bash
python3 run_all.py
```

Run all steps without cleaning up created test data:

```bash
python3 run_all.py --no-cleanup
```

Run a single step via `run_all.py` or directly as a standalone script:

```bash
python3 run_all.py --step 1
python3 steps/step_01_health_settings.py
python3 steps/step_02_schemas_derivations.py
```

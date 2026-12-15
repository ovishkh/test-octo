# Services & Capabilities We Can Deliver with Octo

Based on the live Octo API (`v1.3.0`) and OpenAPI specification (`1.2.1`), Octo provides a complete memory, signal-extraction, and context-assembly backend.

## 1. Task-Ready Memory & Context Assembly
- **Prompt-ready entity context** (`GET /v1/entities/{entity_id}/context?task=...`): Returns an entity summary, cited event IDs, active signals, and recent events formatted for LLM prompts.
- **Windowed context jobs** (`POST /v1/entities/{entity_id}/context-windows`): Computes context over a bounded slice of events (`event_limit`, `events_from`, `events_to`) asynchronously.
- **Entity summaries** (`GET /v1/memories`, `PUT /v1/settings/memory`): Configurable rolling memory window (`recent_events_window`), summary length (`summary_max_sentences`), and backfill/reprocess jobs.

## 2. Custom Signal Extraction & Versioning
- **AI-assisted schema authoring** (`POST /v1/signal-schemas/suggest`): Drafts a signal schema from a plain-English description and use case (`draft` and `dry_run` modes).
- **Rich signal types & lifecycles** (`POST /v1/signal-schemas`):
  - Types: `enum`, `multi_enum`, `number`, `boolean`, `text`, `list`, `date`
  - Classes: `stable`, `volatile`, `open_until_resolved` (e.g., tracking open support/billing issues until resolved)
- **Schema versioning & backfill** (`PATCH /v1/signal-schemas/{key}`, `GET .../versions`, `POST .../backfill`): Evolves schemas without losing history and can backfill past events.
- **Ready-made signal packs** (`POST /v1/packs/{name}/install`): One-call installation of prebuilt signal sets.
- **Human-in-the-loop overrides** (`PUT /v1/entities/{entity_id}/signals/{schema_key}`): Lets operators or apps manually override a signal value with an audit trail.

## 3. Derived Scores & Health Metrics
- **Derivations** (`POST /v1/derivations`, `GET /v1/entities/{entity_id}/derivations`): Computes weighted composite scores (e.g., account health, churn risk) from underlying signals.

## 4. Multi-Channel Ingestion
- **Single & batch events** (`POST /v1/events`, `POST /v1/events/batch`): Ingests up to 100 events per batch with idempotency keys and `alt_ids` (e.g., email, phone).
- **Document ingestion** (`POST /v1/files`): Uploads PDF, DOCX, TXT, or Markdown files and chunks them into entity events.
- **Playground generator** (`POST /v1/playground/sample-events`): Generates realistic test events for rapid prototyping.

## 5. Entity Identity Resolution
- **Merge & Split** (`POST /v1/entities/{entity_id}/merge`, `POST /v1/entities/{entity_id}/split`): Combines duplicate customer records or splits incorrectly merged events/aliases into a new entity.

## 6. Search & Signal Queries
- **Semantic & filtered search** (`POST /v1/search`, `POST /v1/search/reindex`): Searches entities by natural-language query and structured filters.
- **Signal-based segmentation** (`GET /v1/signals`): Queries entities matching signal values.

## 7. Connectors, Webhooks & Writeback
- **Connector catalogue** (`GET /v1/connectors`): Built-in OAuth and webhook connectors (e.g., HubSpot and other CRM/support tools).
- **AI payload mapping** (`POST /v1/connections/suggest-mapping`): Automatically maps arbitrary webhook JSON payloads (e.g., Zendesk tickets) into Octo canonical events.
- **Dead-letter queue & replay** (`GET /v1/dead-letters`, `POST /v1/dead-letters/{id}/replay`): Inspects and retries failed ingests.
- **Writeback rules** (`GET/POST/PATCH /v1/writeback/rules`, `GET /v1/writeback/attempts`): Pushes updated signals or derivations back to connected external tools.

## 8. Multi-Tenant Operations, Billing & Observability
- **Usage & spend controls** (`GET /v1/plan`, `GET /v1/usage`, `PUT /v1/usage/spend-cap`, `/v1/billing/*`).
- **BYOK LLM support** (`GET/PUT/DELETE /v1/settings/llm`): Supports `openai`, `anthropic`, and `openrouter`.
- **Audit & request monitoring** (`GET /v1/activity`, `GET /v1/requests`, `GET /v1/requests/stats`).

# Gaps, Bugs & Missing Features Observed

These findings are directly observed from running the test suite against `https://api-octo.levit8.dev` (`v1.3.0`) and inspecting `https://octo.levit8.dev/openapi.json` (`1.2.1`).

## 1. Confirmed Backend Bug
- **`DELETE /v1/entities/{entity_id}` returns `HTTP 500` (`internal_error`)** when the target entity has associated file uploads (`POST /v1/files`) or context-window jobs (`POST /v1/entities/{entity_id}/context-windows`).
  - Entities that only had events (`POST /v1/events`, `POST /v1/events/batch`, `merge`, `split`) deleted cleanly with `HTTP 200`.
  - Likely cause: a missing cascade delete or foreign-key constraint on `context_windows` or `files` in the backend.

## 2. Missing CRUD Endpoints in OpenAPI `1.2.1`
Several resources support creation (`POST`) and listing (`GET`), but lack `DELETE` (and sometimes `PATCH`/`GET` by ID):

| Resource | Available Methods | Missing |
|---|---|---|
| `/v1/projects` | `GET`, `POST`, `GET /{project_id}` | `PATCH /{project_id}`, `DELETE /{project_id}` |
| `/v1/derivations` | `GET`, `POST` | `GET /{key}`, `PATCH /{key}`, `DELETE /{key}` |
| `/v1/connections` | `GET`, `POST`, `GET /{id}`, `PATCH /{id}` | `DELETE /{id}` |
| `/v1/writeback/rules` | `GET`, `POST`, `PATCH /{rule_id}` | `DELETE /{rule_id}` |
| `/v1/files` | `POST` | `GET` (list/metadata), `DELETE /{file_id}` |
| `/v1/events` | `GET`, `POST`, `POST /batch` | `GET /{event_id}`, `DELETE /{event_id}` |

## 3. Async Extraction & Job Visibility Gaps
- **No extraction completion signal**: After `POST /v1/events` or `POST /v1/events/batch`, `GET /v1/entities/{id}/signals`, `GET /v1/memories`, and `POST /v1/search` returned empty arrays immediately after ingestion. There is no job ID returned on event ingestion and no webhook/status endpoint to track when signal extraction or summarization finishes.
- **Context-window jobs stay `pending` without ETA**: `POST /v1/entities/{id}/context-windows` returns `202` with `status: "pending"`, and remained `pending` during short polling.

## 4. LLM Configuration Ambiguity
- `GET /v1/settings/llm` returned `{"connected": false, "provider": null, ...}` on the trial tenant. The API does not indicate whether signal extraction and summarization fall back to a platform-managed LLM or remain paused until a tenant BYOK key is configured.

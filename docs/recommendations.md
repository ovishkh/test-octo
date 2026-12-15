# Recommendations (What Should Be)

## 1. High-Priority Fixes
1. **Fix `DELETE /v1/entities/{entity_id}` `HTTP 500`**:
   - Ensure deleting an entity cascades cleanly across `context_windows`, `files`, `signals`, `aliases`, and `events` so GDPR/cleanup deletions never fail with `internal_error`.
2. **Clarify LLM Extraction Status**:
   - Return an explicit field in `/v1/settings/llm` or `/v1/health` (e.g., `extraction_mode: "managed" | "byok_required"`) and surface a clear status on entities/events if extraction is skipped due to a missing LLM key.

## 2. API Completeness (CRUD Symmetry)
Add the missing lifecycle endpoints so developers can manage all resources via API without manual database/console cleanup:
- `DELETE /v1/projects/{project_id}` and `PATCH /v1/projects/{project_id}`
- `GET /v1/derivations/{key}`, `PATCH /v1/derivations/{key}`, `DELETE /v1/derivations/{key}`
- `DELETE /v1/connections/{connection_id}`
- `DELETE /v1/writeback/rules/{rule_id}`
- `GET /v1/files` and `DELETE /v1/files/{file_id}`
- `DELETE /v1/events/{event_id}` (important for correcting bad ingests or compliance)

## 3. Async Observability & Developer Experience
- **Event ingestion job tracking**: Return an optional `extraction_job_id` (or entity `processing_status: "idle" | "queued" | "processing"`) so callers know when signals, memories, and search indexes are up to date.
- **Webhook notifications**: Emit tenant webhooks for `signal.updated`, `context_window.completed`, and `dead_letter.created`.
- **Context-window validation docs**: Highlight in `/docs` that `POST /v1/entities/{id}/context-windows` requires at least one of `event_limit`, `events_from`, or `events_to` (calling it with `limit` returns `422`).

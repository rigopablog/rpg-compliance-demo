> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Architecture
- Stack (frontend/backend/hosting): Demo now: Python CLI (`demo/triage.py`) + `demo/cases.json`, no frontend, no hosting. Pilot target: agent layer self-hosted in client environment/VPC; frontend/backend stack chosen per client constraints, not pre-claimed. Watchman (moov-io, Apache-2.0) via Docker on private network for sanctions screening now. Databunker (MIT) PII vault later, real-data pilot only. OpenSanctions PEP API via credits (2,000 on hand, logged per screen).
- Folder structure: `demo/` cases + triage script; `docs/` one-pager, security packet, 01–08 filled docs. Future code folders added only when built; update this doc same change.
- External services / APIs: Watchman (private, unauthenticated API — never public internet); OpenSanctions (PEP, credit-logged); KYC/IDV partners (e.g. Didit/SEON/Shufti — integrate, never build competing engine); LLM provider named per client before any production PII, with DPA and retention terms.
- Env vars (names only, never values in chat/repo): `OPENSANCTIONS_API_KEY`, `WATCHMAN_BASE_URL` (private network), `LLM_PROVIDER_API_KEY` (per client, if used), `DATABASE_URL` (pilot only). Values in secure vault/environment only.
- Environments: dev = synthetic demo local; preview = synthetic/redacted only, shareable internally; prod = client environment only after MSA/NDA/DPA, security review, named approver. No production PII in dev/preview.
- Deployment + rollback: Self-hosted deployment per client runbook; version-pin model/rules in audit log; backups, timeouts/retries, rate limiting, idempotency scoped per deployment; rollback = redeploy prior pinned version, preserve audit logs, never delete evidence.

## Update 2026-12-28 — Marble evaluated
- Marble core: Elastic License 2.0 (source-available, not OSI). Free self-hosted core; Enterprise licensed (SSO, AI review, analytics, support). ELv2 prohibits providing Marble to third parties as hosted/managed service with substantial features. Implication: client self-hosts in own infra, RPG integrates/consults; RPG-operated managed Marble for clients needs Enterprise license/legal check first. Sources: docs.checkmarble.com/docs/opensource-1, github.com/checkmarble/marble README.
- Docker quick start: Docker+Compose+Git, 4GB RAM, 10GB disk, clone repo, cp .env.dev.example .env.dev, docker compose -f docker-compose-dev.yaml --env-file .env.dev.example up. Production: Postgres/Redis/blob/Firebase, screening Elasticsearch/Motiva.
- API: POST /v1/decisions with scenario_id+trigger_object, Bearer key; outcomes approve/review/block_and_review/decline, score=sum rule modifiers. RPG maps review/block to human officer, never auto action.
- Watchman: moov/watchman Docker :8084, GET /v2/search?name=&type=person&minMatch=0.80, private only.
- Local code: demo/screening.py, demo/marble_client.py, demo/scoring.py, fixture-labeled fallback when not configured.

## Update 2026-12-28 — Own-engine pivot APPROVED by Rigoberto
- Decision: build RPG's own thin Python rules+case engine as the product.
  Do not found the company on Marble/Tazama/Jube (license/managed-service,
  AGPL, and Kubernetes-weight reasons in research notes). Marble = fallback
  only, client self-hosts/licenses directly (ELv2), never RPG-managed.
- v0 implemented: `demo/engine.py` + `demo/rules.json` (rules-as-data,
  versioned `own-engine-v0.1.0`, deterministic reason codes EN/ES),
  JSON case queue (status `pending_human_decision` until a named human
  decides), `demo/scoring.py` delegates to the engine, `demo/triage.py`
  runs queue+audit. Scores on 4 synthetic cases: 82/82/65/5.
- Audit hash-chain design: append-only entries `{seq, ts, event, actor,
  payload, prev_hash, hash}` where `hash = sha256(prev_hash + canonical_json
  (entry without hash))`, genesis prev_hash = 64 zeros. `verify()` recomputes
  the chain; any tampered entry fails. Pilot: same columns in PostgreSQL,
  append-only role (no UPDATE/DELETE), rules version pinned per decision,
  periodic export/backup off-VPS. Hash chain proves tampering, not truth of
  inputs — human decision + reason stay mandatory.
- Pilot target stack: FastAPI + PostgreSQL + Docker Compose (same shape on
  Rigoberto VPS and client VPC), RBAC, bilingual UI, LLM summaries with
  mandatory human approval + prompt/output logging, Watchman container
  (Apache-2.0, localhost/private only), OpenSanctions Screening API adapter
  (PEP, vault key, credits logged), CSV/REST ingestion, backtest mode.
- Guardrails in code: no auto-close/file/freeze action exists; engine
  recommendation is advisory (`auto_action: None`); `human_decide` rejects
  auto actions and unnamed/engine actors.

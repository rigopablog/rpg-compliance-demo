# RPG Compliance Demo (internal, synthetic only)

Own thin Python rules+case engine (pivot approved 2026-12-28) + Watchman
(sanctions, Apache-2.0) + OpenSanctions (PEP) + bilingual EN/ES agent layer,
human-in-loop. Officer decides; never auto-close/file/freeze.

## Architecture
- Now (v0): `demo/engine.py` deterministic rules engine, rules-as-data in
  `demo/rules.json` (versioned, reason codes EN/ES), JSON case queue,
  append-only hash-chained audit log (`sha256(prev_hash + canonical entry)`,
  tamper-evident, `verify()` in tests). `demo/triage.py` runs the 4 synthetic
  cases: scores 82/82/65/5, all pending human decision.
- Pilot target: FastAPI + PostgreSQL (cases, decisions, audit table with
  prev_hash/hash columns, append-only) + Docker Compose on Rigoberto's VPS,
  same shape inside a client VPC. Watchman container private/localhost only
  (unauthenticated API), OpenSanctions Screening API adapter for PEP
  (key from vault, credits logged). CSV/REST ingestion, backtest mode.
- Marble: fallback only. Core is Elastic License 2.0 (source-available, not
  OSI open source); ELv2 prohibits offering it to third parties as a
  hosted/managed service. Only viable if a client self-hosts and licenses
  Marble directly, RPG integrates via API/webhooks. `demo/marble_client.py`
  is a fixture-labeled stub, not the product engine.

Run: `python3 demo/triage.py` · Tests: `python3 tests/test_demo.py` ·
Dataset: `python3 demo/generate_dataset.py` · Watchman:
`docker compose up watchman` then
`curl 'http://127.0.0.1:8084/v2/search?name=Test&type=person&minMatch=0.80'`

Env names only in .env.example, values in vault. No merge/deploy/DNS without
Rigoberto approval. All cases, scores and dataset are synthetic fixtures,
labeled. No accuracy, client, pilot or revenue claim.

## VPS deploy
See docs/VPS-DEPLOY.md. Watchman localhost-only, reverse proxy + auth in
front of any UI, secrets in VPS env/vault only.

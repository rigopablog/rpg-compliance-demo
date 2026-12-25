# RPG Compliance Demo

AI compliance alert triage, synthetic data only. Watchman sanctions screening now, Databunker PII vault later, OpenSanctions PEP with credits.

Governance: Kotal leads, Skeptic questions, Rigoberto approves external sends.
YC Summer 2027 target Apr 26.

## Watchman screening

Private Docker Watchman on localhost. Four synthetic cases. PEP off.

```bash
bash scripts/fetch_lists.sh
docker compose up -d
python3 scripts/screen_watchman.py
```

Details: [docs/watchman-screening.md](docs/watchman-screening.md).

# Watchman screening step

Internal demo only. Synthetic names. PEP off. No freeze, filing, or outreach.

## What this step does

Private Moov Watchman runs in Docker on localhost. It loads OFAC, EU, UK, and UN lists and screens the four synthetic cases. Each query logs list hashes, query time, top score, nearest listed row, hits at 0.80, and a recorded disposition.

A score at or above 0.80 stays `pending_human_review`. A score below 0.80 is logged with the nearest listed row. No score auto-freezes an account or files a report.

Lists are downloaded once onto the host, then mounted into the container. After that, screening queries stay on `127.0.0.1`. Refresh is off for this demo so the run stays pinned to the loaded files.

## Run it

```bash
bash scripts/fetch_lists.sh
docker compose up -d
python3 scripts/screen_watchman.py
python3 tests/test_demo_inputs.py
```

Watchman UI and API: `http://127.0.0.1:8084`. Do not publish these ports.

The screening log is written to `artifacts/watchman-screening-log.json`.

## Run on 25 Dec 2026, 12:33 PM America/Manaus

Watchman v1.7.1-slim on `127.0.0.1:8084`. Lists: us_ofac 19,635, eu_csl 8,009, uk_csl 6,478, un_csl 1,008. Control query scored 1.0 on OFAC SDN 48603. Eleven synthetic queries, 0 hits at 0.80, PEP off, 0 paid credits. Highest synthetic score 0.526 on SUBJ-CASH-004. Demo-scripted dispositions cleared all four cases. Nothing frozen, filed, or sent.

Rigoberto has not independently re-scored the rows.

## Held out

- OpenSanctions PEP lists and any API key
- Databunker
- Account freeze
- ROS or SAR filing
- Outreach

Not legal advice.

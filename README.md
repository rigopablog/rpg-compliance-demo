# RPG Compliance Demo

Internal demo. Synthetic cases plus public labeled fraud datasets. Not legal advice. No outreach.

## What runs

- Scores every PaySim row (6,362,620) and IEEE-CIS row (590,540) with a fraud score, indicators, and fraud / non-fraud labels.
- Screens the four synthetic parties on local Watchman (OFAC, EU, UK, UN). PEP stays off unless `OPENSANCTIONS_API_KEY` is in the environment.
- Didit and SEON stay partner slots. This repo does not build an IDV engine.
- Spanish UI on localhost. A person records the decision. Nothing is filed or frozen.

Client transaction scoring, when a pilot exists, stays inside the client walls. This run used public files only.

## Run

```bash
# public files, not committed
export FRAUD_DATA_DIR=/tmp/fraud-data
python3 scripts/ingest_and_score.py

docker compose up -d
python3 scripts/screen_cases.py
python3 demo/triage.py
python3 demo/server.py
```

Open http://127.0.0.1:8765

## Tests

```bash
python3 -m unittest tests.test_score tests.test_kyc tests.test_cases -v
```

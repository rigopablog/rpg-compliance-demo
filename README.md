# RPG Compliance Demo

AI compliance alert triage, synthetic data only. Watchman sanctions screening now, Databunker PII vault later, OpenSanctions PEP with credits.

Governance: Kotal leads, Skeptic questions, Rigoberto approves external sends.

The repo note currently names Summer 2027. Spring 2027 on-time is 22 Feb 2027, 8:00 PM PT. Rigoberto has not locked the batch in this repo.

## Run the demo

Watchman stays on localhost. Do not expose it.

```bash
docker compose up -d
npm start
```

Open `http://127.0.0.1:4173`.

If Docker is unavailable, run Watchman v1.7.1 with `INCLUDED_LISTS=us_ofac,eu_csl,uk_csl,un_csl` bound to `127.0.0.1:8084`.

PEP screening calls OpenSanctions `/match/peps` only when `OPENSANCTIONS_API_KEY` is set. Do not put the key in this repo or in chat. Without the key, PEP stays off.

```bash
npm test
node scripts/walkthrough.js
```

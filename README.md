# RPG Compliance Demo

AI compliance alert triage, synthetic data only. Watchman sanctions screening now, Databunker PII vault later, OpenSanctions PEP with credits.

Governance: Kotal leads, Skeptic questions, Rigoberto approves external sends.
YC Summer 2027 target Apr 26.

## Watchman screening

Private Docker step for the four synthetic cases in `docs/demo-spec.md`.

- Image: `moov/watchman:v1.7.1-slim`
- Bind: `127.0.0.1:8084`
- Lists: OFAC, EU, UK, UN
- PEP: off
- Screening line: `0.80`
- Queries: name plus type
- Log: list hashes, query, score, demo-role disposition
- No freeze, filing, or outreach

```bash
bash scripts/run.sh
python3 -m unittest tests.test_fixtures tests.test_screening_log -v
```

Results land in `results/screening-log.json` and `results/screening-log.md`.

## OpenSanctions PEP

PEP is a separate step. The key comes from `OPENSANCTIONS_API_KEY` only. Never commit the key. Never paste it into Slack.

```bash
python3 scripts/screen_pep.py
python3 -m unittest tests.test_pep -v
```

If the key is missing, the script writes a blocked log and spends 0 credits.

## Internal drafts

- `docs/one-pager.md` — EN/ES, internal only
- `docs/security-packet.md` — planned controls, not a certification
- `docs/pilot-loi-draft.md` — unsent
- `docs/yc-application-draft.md` — unsubmitted
- `docs/batch-verdicts.md` — skeptic verdicts for issues #1-6

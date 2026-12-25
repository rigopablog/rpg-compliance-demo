# Demo Spec (internal)
4 synthetic cases: structuring, casino minimal-play, bank funnel, explained cash close. Each: alert, evidence pack, SAR/ROS draft, human decision, audit log.

Watchman sanctions screening is the private Docker step in issue #1. OpenSanctions PEP is issue #2 and stays blocked until the vault key is present.

Watchman step: private Docker screening on those 4 cases. Lists OFAC, EU, UK, UN. PEP off. Log list, query, score, and human disposition. No freeze, filing, or outreach. Case parties live in `cases/synthetic-cases.json`. Run with `bash scripts/run.sh`.

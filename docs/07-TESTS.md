> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Tests — what must never break
- Critical flows: 4 synthetic cases load and triage; evidence pack separates facts/statements/gaps; Watchman screening record logs list/time/score/disposition; OpenSanctions PEP call logs credits; analyst recommend → officer approve/edit/return; SAR/ROS draft generated, never filed; audit event written for every action.
- Auth / payments / data-loss tests: Role checks (analyst cannot approve own recommendation as officer; agent cannot close/file/freeze); Watchman unreachable = fail closed, case open; no secrets in repo/logs; audit log append-only in pilot; backup restore tested before production data. No payments in demo.
- Manual test checklist before launch: Run `python3 demo/triage.py` from repo root, 4 cases print with fraud scores; `python3 demo/server.py` serves the Spanish queue on localhost; seeded must-not-close case caught; Spanish-name screening match human-reviewed; EN/ES narrative reviewed; fixture metrics labeled as targets, not measured results; one-pager/security claims re-checked, no invented pilots/revenue.
- Preview URL tested by: No preview URL yet (local CLI demo). Record tester + date here when preview exists; Rigoberto approval required before external sharing.

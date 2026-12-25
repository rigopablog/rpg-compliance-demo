> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Code Style
- Language / formatter / linter: Demo Python 3 (`demo/triage.py`); format with Black, lint Ruff when code grows beyond demo script. Frontend stack TBD per pilot — formatter/linter chosen and recorded here before first client code.
- Naming: Cases `CASE-<TYPE>-<NNN>`, subjects `SYNTH-<NNN>` in demo. Files kebab-case docs, snake_case Python. No real client/person names in code, fixtures, branches, or commits.
- File size / component rules: Small, single-purpose modules; triage, screening, evidence, narrative, audit separated when built. No giant files; extract before ~300 lines.
- Error handling: Fail closed on screening/auth errors (case stays open, human notified), never silently pass a screen. Log error with case ID, no PII/secrets in logs. Timeouts/retries with idempotency on external calls.
- Comments: why, not what. Comment regulatory/human-in-loop constraints at decision points.
- Commit messages: Imperative, scoped: `Add docs/01-PRD.md`, `demo: add Watchman screening record`. No secrets, client names, or false metric claims in commits/PRs.

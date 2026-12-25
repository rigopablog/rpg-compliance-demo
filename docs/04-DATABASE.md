> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Database
- Tables/entities: Demo now: none — flat `demo/cases.json`. Pilot design entities: `alerts`, `cases`, `evidence_items`, `screening_records`, `narrative_drafts`, `decisions`, `audit_events`, `users/roles`, `credit_ledger` (OpenSanctions usage). Databunker vault entities added later for real PII tokenization only.
- Relationships: Case 1—many alerts/evidence/screening records/drafts/decisions/audit events; decision references approver + draft version; screening record references list set, query, score, human disposition; audit event references actor, role, before/after, model/rule version.
- Who owns each record: Client owns production case/evidence/decision data. RPG owns demo synthetic fixtures and product code. Demo subjects are SYNTH-001..004, no real persons.
- Migrations rule: Versioned, reversible migrations; no destructive migration without backup + Rigoberto/client approval; schema change updates this doc in same PR.
- Backups: Demo: git. Pilot/prod: client-platform backups, tested restore before production data; audit/evidence retention per client policy/law (e.g. Ley 155-17 records at least 10 years art. 43; US BSA SAR support generally 5 years — verify per client).
- Seed/demo data: 4 synthetic cases only (structuring, casino minimal play, funnel, explained cash). Masking real customers is not a substitute. Seed must never contain real PII, client names, or production credentials.

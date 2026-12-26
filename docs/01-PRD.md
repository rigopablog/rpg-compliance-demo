> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Product (PRD)
- What: Bilingual (EN/ES), self-hosted AI compliance alert-triage layer on top of tools a client already has: alert summary/ranking, evidence pack, SAR/ROS narrative draft, sanctions/PEP screening record, reconstructable audit trail. Demo only at this stage.
- For whom: Banks, fintechs, gaming operators, and cooperativas whose analysts clear AML/fraud alert queues; first pilots private, no-PII. Government work via subcontract/micro-pilot, not prime federal bids.
- Problem / pain point: Analysts manually gather evidence, summarize cases, draft narratives, and log decisions. RPG does not replace the monitoring/KYC platform; it helps clear the queue with human decision-making.
- Core flows (max 5):
  1. Ingest synthetic/redacted alert queue (demo: `demo/cases.json`, 4 cases) plus public labeled PaySim and IEEE-CIS transactions scored with fraud/non-fraud, score, and indicators. Client rows stay inside client walls.
  2. Triage: explain why alert fired; separate verified facts, customer statements, open gaps.
  3. Evidence pack: chronology, KYC snapshot, transaction/gaming history, prior alerts, source/destination of funds, disposition checklist.
  4. Screening record: Watchman sanctions screen now; OpenSanctions PEP via credits; log list set, query time, score, human disposition.
  5. Human decision: analyst recommends, BSA/AML or compliance officer approves/edits/returns; SAR/ROS draft only, audit-logged.
- Demo cases: CASE-STR-001 structuring ($9,800/$9,700/$9,900); CASE-MIN-002 casino minimal play ($25,000 in, $200 play, $24,800 out); CASE-FUN-003 funnel (12 deposits, $45,000 wire out); CASE-CASH-004 explained cash ($16,200, synthetic vehicle invoice, close with reason, cash report still drafted).
- Out of scope (explicit): No auto-closing alerts, no auto-filing SAR/ROS, no auto-freeze, no replacing compliance officer, no legal advice, no client banking credentials, no competing KYC/IDV engine, no real PII in demo, no SOC 2/FedRAMP/clearance claim, no invented pilots/revenue/logos/metrics.
- Success metric: Demo metrics are fixture targets until measured vs manual baseline on same cases (time per case, evidence completeness, QA overturns, seeded must-not-close catch rate). Business signal: paid pilot/LOI, not asserted in advance.
- Pricing / who pays: Client pays. Automation/Triage Sprint from $1,500 (~2 weeks, one alert type); AI Agent Build from $3,500; Atlas/private infrastructure from $750/mo. US onboarding note: EIN pending (SS4 delivered IRS Dec 21, 2026).

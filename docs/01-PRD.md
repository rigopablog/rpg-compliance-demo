> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Product (PRD)
- What: Bilingual (EN/ES), self-hosted AI compliance product built on RPG's own thin Python rules+case engine (pivot approved by Rigoberto 2026-12-28): deterministic rules-as-data with reason codes, case queue, evidence pack, SAR/ROS narrative draft, Watchman sanctions + OpenSanctions PEP screening record, hash-chained audit trail. Integrates with tools a client already has; Marble is fallback only if a client self-hosts/licenses it directly (ELv2, never RPG-managed). Demo only at this stage.
- For whom: Banks, fintechs, gaming operators, and cooperativas whose analysts clear AML/fraud alert queues; first pilots private, no-PII. Government work via subcontract/micro-pilot, not prime federal bids.
- Problem / pain point: Analysts manually gather evidence, summarize cases, draft narratives, and log decisions. RPG owns the triage engine and helps clear the queue with human decision-making; it does not replace the compliance officer or a client's KYC/IDV provider.
- Core flows (max 5):
  1. Ingest synthetic/redacted alert queue (demo: `demo/cases.json`, 4 cases).
  2. Triage: explain why alert fired; separate verified facts, customer statements, open gaps.
  3. Evidence pack: chronology, KYC snapshot, transaction/gaming history, prior alerts, source/destination of funds, disposition checklist.
  4. Screening record: Watchman sanctions screen now; OpenSanctions PEP via credits; log list set, query time, score, human disposition.
  5. Human decision: analyst recommends, BSA/AML or compliance officer approves/edits/returns; SAR/ROS draft only, audit-logged.

## Diagrams

### Flow — ingestion to human decision

Target pilot flow (demo uses synthetic `demo/cases.json` in place of a client feed). The agent prepares; the human officer decides. There is no auto-close, auto-file, or auto-freeze path.

```mermaid
flowchart TD
    A["Ingestion: CSV or REST feed"] --> B["Own Python rules engine"]
    B --> C["Watchman sanctions screening"]
    B --> D["OpenSanctions PEP screening"]
    C --> E["Explainable score with reason codes"]
    D --> E
    E --> F["Case queue"]
    F --> G["Agent summary EN and ES"]
    G --> H{"Human officer decides"}
    H -->|"Escalate or request EDD"| F
    H -->|"Close with reason"| I["Audit log hash-chained"]
    H -->|"Approve filing"| J["ROS draft for officer review"]
    J --> I
    H -.->|"Never auto-close, auto-file, or auto-freeze"| K["Blocked by design"]
```

### Components — VPS Docker

Self-hosted on Rigoberto's VPS for the demo, same shape inside a client VPC for a pilot. Watchman has an unauthenticated API, so it binds to localhost on a private network and is never exposed publicly.

```mermaid
flowchart TD
    subgraph VPS["VPS Docker Compose"]
        P["Reverse proxy HTTPS plus auth"] --> U["Analyst UI and API"]
        U --> R["Python rules and scoring engine"]
        R --> DB[("PostgreSQL cases and audit")]
        R --> W["Watchman sanctions 127.0.0.1:8084 private only"]
        R --> Q["Case queue and agent summaries"]
        Q --> DB
    end
    R -->|"API key from vault, credits logged"| OS["OpenSanctions PEP API"]
    U --> O["Human officer browser"]
```

- Demo cases: CASE-STR-001 structuring ($9,800/$9,700/$9,900); CASE-MIN-002 casino minimal play ($25,000 in, $200 play, $24,800 out); CASE-FUN-003 funnel (12 deposits, $45,000 wire out); CASE-CASH-004 explained cash ($16,200, synthetic vehicle invoice, close with reason, cash report still drafted).
- Out of scope (explicit): No auto-closing alerts, no auto-filing SAR/ROS, no auto-freeze, no replacing compliance officer, no legal advice, no client banking credentials, no competing KYC/IDV engine, no real PII in demo, no SOC 2/FedRAMP/clearance claim, no invented pilots/revenue/logos/metrics.
- Success metric: Demo metrics are fixture targets until measured vs manual baseline on same cases (time per case, evidence completeness, QA overturns, seeded must-not-close catch rate). Business signal: paid pilot/LOI, not asserted in advance.
- Pricing / who pays: Client pays. Automation/Triage Sprint from $1,500 (~2 weeks, one alert type); AI Agent Build from $3,500; Atlas/private infrastructure from $750/mo. US onboarding note: EIN pending (SS4 delivered IRS Dec 21, 2026).

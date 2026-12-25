# RPG Development — AI Compliance Alert Triage
### Internal draft — Dec 25, 2026. Not for external use without Rigoberto approval. No outreach sent.

**The bilingual, self-hosted agent layer on top of the compliance tools you already have.**

Banks, fintechs, gaming operators, and cooperativas do not need another monitoring platform. Their analysts need help clearing the alert queue: gathering evidence, summarizing cases, drafting SAR/ROS narratives, and keeping a reconstructable audit trail — in English and Spanish, with data staying inside their walls.

RPG builds that layer.

## What it does
- **Alert triage:** ranks and summarizes synthetic/redacted alert queues, explains why an alert fired, separates verified facts from customer statements and open gaps.
- **Evidence packs:** case chronology, KYC profile snapshot, transaction/gaming history, prior alerts, source/destination of funds, disposition checklist.
- **SAR / ROS narrative drafts:** who, what, when, where, why — structured for analyst edit and compliance-officer approval. Draft only, never filed by the agent.
- **Sanctions screening record:** Watchman (open-source, Apache-2.0) screening step in the demo — list set, query time, score, human disposition logged. OpenSanctions PEP screening available via credits (2,000 credits on hand, logged per screen).
- **Audit trail:** actor, role, timestamp, before/after values, model/rule version, rationale, approver.

## Human-in-the-loop, always
The agent drafts and recommends. A named analyst recommends disposition; the BSA/AML or compliance officer approves, edits, or returns. No auto-closing alerts. No auto-filing SARs/ROS. No replacing the compliance officer. No legal advice. No logging in with client banking credentials.

## Demo (synthetic data only)
Four invented cases, no real PII, no client names:
1. Structuring — repeated cash just under reporting thresholds
2. Casino minimal play — large cash-in, little gaming, cash-out
3. Bank funnel — multiple deposits, rapid wire out
4. Explained cash — documented source, close with written reason, cash report still drafted

Metrics in the demo are labeled fixture targets until measured against a manual baseline on the same cases. We do not claim paid pilots, revenue, or client logos we do not have.

## Why RPG
- Founder-operator: 8+ years fraud/AML — Scotiabank Fraud Deterrence Analyst 2021–2025, AML Advisor at Horatio in 2026 (gambling AML).
- EN/ES native delivery, Dominican Republic / LatAm regulatory fluency (Ley 155-17 PLAFT, ROS to UAF in 5 business days) plus US BSA SAR practice.
- Self-hosted deployment: agent runs in client environment/VPC; sensitive data does not leave client walls.
- No platform migration: sits on top of existing KYC, screening, and monitoring vendors. Partner for IDV/screening data, never build a competing KYC engine.

## Entry offers
- **Automation / Triage Sprint — from $1,500, ~2 weeks:** one alert type, synthetic or redacted sample, evidence pack + narrative draft + audit log.
- **AI Agent Build — from $3,500:** production workflow, integrations, Spanish intake/EDD/reporting variants.
- **Atlas / private infrastructure — from $750/mo:** managed or self-hosted support, monitoring, tuning.

US vendor onboarding note: EIN pending (SS4 delivered to IRS Dec 21, 2026); private no-PII pilots first, bank/SLED onboarding when EIN, insurance, and security review are ready. Government work via subcontract/micro-pilot, not prime federal bids.

## Resumen en español
RPG Development construye la capa de agentes de IA, bilingüe y autoalojada, sobre las herramientas de cumplimiento que la institución ya tiene: clasificación de alertas, paquetes de evidencia, borradores de narrativas SAR/ROS y registro de auditoría reconstruible. El agente redacta y recomienda; el analista y el oficial de cumplimiento deciden. Sin cierre automático de alertas, sin presentación automática de reportes, sin credenciales bancarias del cliente. Demostración con datos sintéticos únicamente, sin datos personales reales. Entrada: sprint desde US$1,500, construcción desde US$3,500, infraestructura privada desde US$750/mes.

---
*Internal draft. Claims checked against target-clients, competitors, readiness-gaps, and YC plan files, Dec 25, 2026. Verify any deadline, price, or regulatory statement before external use.*

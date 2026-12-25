# RPG Development — Security Packet (Internal Draft)
### Dec 25, 2026. Not for external use without Rigoberto approval. Describes demo/pilot design; production controls are finalized per client review.

## 1. Scope and current state — honest baseline
- Current demo uses **synthetic data only**. No real PII, no client names, no production credentials, no live filing to BSA E-Filing or goAML.
- No SOC 2 Type II audit, FedRAMP, or clearance claimed. SOC 2 readiness (policies/controls) is planned when revenue/client review justifies it.
- EIN pending (SS4 delivered IRS Dec 21, 2026); US bank/SLED vendor onboarding, W-9, insurance, and security review happen before production data access.
- This packet is a design and governance statement, not legal advice and not a compliance certification.

## 2. Architecture — self-hosted by default
```
Client environment / VPC (data stays in client walls)
  Alert queue export (synthetic/redacted first)
        |
  RPG agent layer  -- evidence pack, summary, SAR/ROS draft, audit log
        |                    |
  Watchman (private)    Human analyst -> Compliance officer decision
  sanctions screening   (approve / edit / return, logged)
        |
  Optional: OpenSanctions PEP API (credits, logged per screen)
  Later: Databunker PII vault for real-data pilot
```
- Agent runs in client-controlled infrastructure where feasible; RPG does not require client banking credentials, ever.
- Watchman screening service stays on private network only — its API is unauthenticated by design and must never be exposed to the public internet.
- LLM sub-processors: named per deployment before production use; client chooses provider/model and data-retention terms. No production PII is sent to an LLM provider without client written approval and DPA.

## 3. Data handling
- **Demo:** generated synthetic cases only; masking real customers is not used as a substitute.
- **Pilot:** redacted/masked exports first; real PII only after MSA/NDA/DPA, security review, and named client approver.
- **Later real-data layer:** Databunker (MIT-licensed PII/KYC vault, tokenization, AES-256, audit) is the planned vault for a real-data pilot. It is not in the synthetic demo — adding it now would add complexity with no PII to protect.
- **OpenSanctions PEP:** API key held in secure vault / environment variable only, never in chat, Slack, or git. Credits (2,000 on hand) logged per screen in cost sheet; PEP results are screening signals for human review, not automatic dispositions.
- **Retention:** audit/evidence records retained per client policy and applicable law — e.g., Ley 155-17 diligence/analysis records at least 10 years (art. 43), US BSA SAR support generally 5 years. Demo data deletable on request; production retention set in DPA.
- **Confidentiality / tipping-off:** customer-facing scripts never reveal a report is under review (Ley 155-17 art. 63 principle). Internal thresholds stay out of customer text.

## 4. Access control and audit
- Least-privilege accounts, named users, role separation: analyst recommends, compliance officer approves/returns, admin manages config.
- Every agent action logged: event/case ID, timestamp with timezone, actor and role, action, before/after values, evidence snapshot, rule/model version, disposition rationale, approver, language, retention class.
- Screening reconstructability: list set, query, query time, score, and human disposition recorded — a bare "no hit" line is not accepted as a completed screen.
- Secrets in vault/environment only; no secrets in repositories, tickets, or chat. Secret rotation on personnel/vendor change.

## 5. Encryption and network
- TLS in transit for any network call; encryption at rest via client platform controls (disk/database) in production deployment.
- Private networking for screening and agent services; inbound access restricted to client-approved paths; no public exposure of Watchman.
- Backups, rollback, timeouts/retries, rate limiting, and idempotency for payment/webhook-adjacent workflows per RPG production-readiness checklist, scoped per deployment.

## 6. AI governance / model risk
- Human-in-the-loop: agent drafts, human decides. No auto-close, no auto-file, no auto-freeze.
- Explainability: evidence pack cites source records; narrative separates verified facts, customer statements, and gaps.
- False-positive handling measured, not asserted: demo metrics labeled fixture targets until measured vs manual baseline; QA overturns and seeded must-not-close cases tracked.
- Bias/quality review: Spanish-name screening matching tested before production reliance; PEP/sanctions hits always human-reviewed.
- Model/rule version pinned in audit log so a decision can be reconstructed later.

## 7. Incident response (pilot baseline)
- Named RPG contact and client contact in MSA; suspected data incident notified to client without undue delay per DPA terms.
- Containment first: revoke keys/access, preserve audit logs, no deletion of evidence.
- Post-incident note: timeline, data classes affected (synthetic/redacted/production), root cause, corrective action.

## 8. Vendor / sub-processor transparency
| Component | Role | Status |
|---|---|---|
| Watchman (moov-io, Apache-2.0) | Sanctions screening OFAC/EU/UK/UN/FinCEN lists | Use now in demo, private network |
| OpenSanctions | PEP/sanctions data via API credits | Credits on hand, log per screen, key in vault |
| Databunker (MIT) | PII/KYC vault, tokenization | Later, real-data pilot only |
| KYC/IDV vendors (e.g. Didit/SEON/Shufti) | Identity checks | Partner/integrate, not built by RPG |
| LLM provider | Drafting/summarization | Named per client before production PII |

## 9. Contracts and onboarding checklist (before production)
MSA + NDA + DPA, human-in-the-loop clause, no-banking-credentials clause, liability cap, IP ownership, insurance (E&O/cyber) when bank/SLED deal requires it, EIN/W-9 or W-8BEN-E as applicable, DR RPE/SECP and RNC requirements verified for Dominican government sales.

## Resumen en español
Paquete de seguridad interno: demostración solo con datos sintéticos, sin datos personales reales ni credenciales de producción. Despliegue autoalojado para que los datos permanezcan en la institución. Watchman para cribado de sanciones en red privada; OpenSanctions para PEP con créditos registrados y clave en bóveda segura; Databunker como bóveda de datos personales en una fase posterior con datos reales. El agente redacta, el humano decide: sin cierre ni presentación automática. Sin certificación SOC 2/FedRAMP reclamada; controles de producción se finalizan en la revisión de seguridad de cada cliente.

---
*Internal draft, Dec 25, 2026. Verify regulatory citations and vendor terms before external use.*

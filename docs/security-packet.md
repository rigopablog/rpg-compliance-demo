# Security packet draft

Internal only. Planned design for a synthetic demo and a later self-hosted pilot. Nothing here is a live control, a SOC 2 report, or a customer commitment.

## Current state

There is no production deployment, no chosen host, no chosen LLM vendor, no penetration test, and no SOC 2 report. This packet records the intended boundary. It does not prove every control exists.

GitHub currently reports `rigopablog/rpg-compliance-demo` as **public**, even though the 25 Dec 2026 ask was a private repo. Treat that as an open risk until Rigoberto confirms the intended visibility.

## Self-hosted diagram

Planned path for a later pilot. The current demo uses generated cases only.

| Step | Component | Data that may enter | Leaves the host? |
| --- | --- | --- | --- |
| 1 | Analyst browser | Synthetic case IDs and notes | No, if the app stays on the private host |
| 2 | Triage app | Alert, pack, draft narrative, decision | No filing connection |
| 3 | Watchman, private network | Name and type sent for sanctions search | List download only. Bind is `127.0.0.1:8084`. Do not expose the API publicly. |
| 4 | OpenSanctions PEP, later live run | Synthetic name sent to the hosted match API | Yes. Needs the vault key. Not run on 25 Dec 2026 because the key was absent. |
| 5 | Case store and audit log | Decision, rationale, snapshot hash | No, unless an export is approved and logged |
| 6 | LLM draft step | Only the fields needed to draft | Yes, if a hosted model is used. Vendor not chosen. |
| 7 | Databunker vault, later | Real PII tokens, if a live pilot ever starts | Stays in the vault host. Not in the demo. |

### Now: synthetic demo

- Generated subjects, accounts, tickets, and invoices.
- Watchman v1.7.1-slim on localhost. Lists: OFAC, EU, UK, UN. PEP off for that engine.
- Independent re-run on 25 Dec 2026, 12:44 PM America/Manaus: 11 queries, 0 hits at 0.80, control OFAC SDN 48603 scored 1.0.
- No customer documents. Submit path absent.

### Later: live pilot, not approved

- Would need a named host, access control, and retention class.
- Would need a vault before real PII is stored.
- Would need a written LLM data rule before any prompt leaves the host.
- Would need Rigoberto approval before any real file is loaded.

## Data handling

| Class | Demo rule | Why |
| --- | --- | --- |
| Synthetic case data | Allowed | Generated records cannot be tied to a real person |
| Real customer PII | Forbidden in the demo | Ley 172-13 covers personal data that can identify a person |
| ROS or SAR draft text | Need-to-know, internal | Ley 155-17 article 63 bars tipping off |
| Watchman query | Synthetic names only, private bind | Watchman docs say do not put the service on the public internet |
| OpenSanctions query | Blocked until the key is in the vault | Hosted API. Key never in Slack or git. |
| Audit log | Keep actor, time, action, before and after | A reviewer must rebuild the decision |
| Retention | Demo fixtures can be deleted. A DR production record would use the 10-year class. | Ley 155-17 article 43. US SAR copies are generally 5 years. |
| Cross-border LLM call | Not allowed with real PII until a transfer basis is written | Ley 172-13 article 80 limits international transfer |

## LLM sub-processors

No vendor is selected. A sub-processor list cannot be filled until a model host is chosen. Until then, the only honest line is: no live LLM sub-processor, and no real case text may be sent to a model.

| Item | Status |
| --- | --- |
| Model vendor | Not chosen |
| Region | Not chosen |
| Training on prompts | Must be off in any later contract. Not verified. |
| Prompt contents | Synthetic demo text only, if a model is used at all |
| Human review | Required before a draft is treated as approved |
| Logging | Store that a draft was generated. Do not store secrets in the prompt. |

## Planned layers

### Watchman, in the demo now

- Apache-2.0 sanctions screening. OFAC, EU, UK, UN.
- Runs in Docker. Scores are explainable. Private bind only.
- Does not screen PEPs. A sanctions hit is not a ROS by itself.
- Source: [moov-io/watchman](https://github.com/moov-io/watchman)

### OpenSanctions PEP, wired, live run blocked

- `/match/default` with topics `role.pep` and `role.rca`.
- Key from `OPENSANCTIONS_API_KEY` only. One credit per match query.
- 25 Dec 2026: unauthenticated call returned HTTP 401 `No API key provided.` Key was not in this host environment. Credits used: 0.
- Source: [OpenSanctions matching API](https://www.opensanctions.org/docs/api/matching/) and [PEP usage](https://www.opensanctions.org/docs/coverage/pep/using/)

### Databunker, later

- Open-source vault is MIT and self-hosted. Pro is a paid self-hosted license.
- The synthetic demo does not need a PII vault.
- A live pilot would still leave controller duties with the institution.
- Source: [Databunker OSS overview](https://docs.databunker.org/oss/get-started/overview)

## Security checklist

| Check | Result |
| --- | --- |
| Synthetic-only demo rule written | Yes, in the demo spec |
| Submit path absent | Yes, in the demo spec |
| Watchman kept off the public internet | Yes on the 25 Dec 2026 re-run: `127.0.0.1:8084` |
| Repo visibility matches the private ask | No. GitHub reports public. |
| OpenSanctions key in vault, not git | Key absent on this host. Not committed. |
| LLM vendor and region named | No |
| Access control and MFA | Not built |
| Encryption at rest and in transit | Not built |
| Backup and restore test | Not built |
| SOC 2 report | None. Do not claim it. |
| EIN for US vendor payment | Internal record says pending. Not rechecked here. |
| Incident contact | Not named |

## Sources

- [Ley 155-17](https://www.dgii.gov.do/legislacion/prevencionLavado/marcoLegal/Documents/Ley155-17.pdf)
- [Ley 172-13](https://dgii.gov.do/transparencia/marcoLegal/Documents/Leyes/172-13.pdf)
- [Watchman](https://github.com/moov-io/watchman)
- [OpenSanctions API](https://www.opensanctions.org/docs/api/)

Internal security draft. Not a certification, not legal advice, and not approved for a buyer packet.

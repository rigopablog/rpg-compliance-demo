# Real Case Analysis — RPG Compliance Demo
### SYNTHETIC CASE. Internal draft, Dec 25, 2026. Not for external use without Rigoberto approval.

> **Labeling, read first:** This is a *realistic* case analysis, not a real customer case.
> Every person, account, transaction, date, score, and screening result below is invented
> (synthetic) from public typologies only — structuring and casino minimal-play as described
> in public FinCEN / FATF typology material. No real PII. No real client, bank, casino, or
> institution is named or implied. No paid pilot, revenue, or measured result is claimed.
> Scores are fixture rule-scores for demo purposes, not a trained model and not measured accuracy.
> The agent drafts and recommends; a named human analyst and compliance officer decide.
> Nothing here is filed, frozen, or sent anywhere.

Companion files: `docs/one-pager.md`, `demo/cases.json` (CASE-STR-001 + CASE-MIN-002 combined here),
`demo/triage.py`.

---

## 1. The case in one paragraph

**Subject SYNTH-001/002 (same invented person, two alert types merged for the demo):**
a retail customer with a stated occupation and expected activity that do not match what happens
over 9 days — repeated cash deposits just under the US$10,000 reporting threshold at two branches,
followed by a large casino cash-in, almost no gaming play, and a near-full cash-out presented as
"winnings," then a rapid outbound wire. Either alert alone is explainable. Together, with the KYC
profile, screening record, and chronology in one evidence pack, the pattern is what an analyst
must escalate for a human decision: request source-of-funds / EDD, draft a ROS narrative for
officer review, or close with a written reason if a credible documented explanation arrives.
The demo shows the agent assembling that pack in minutes and stopping at the human decision.

Why merge the two demo cases: structuring (CASE-STR-001: 9,800 / 9,700 / 9,900) and casino
minimal-play (CASE-MIN-002: 25,000 in / 200 play / 24,800 out) are the two typologies a
fraud/AML analyst recognizes instantly, and together they tell one story — *place cash under
the threshold, layer it through a casino, extract it with a cleaner explanation.* That story,
told live in 90 seconds, is the YC demo (§9).

## 2. KYC profile snapshot (synthetic)

| Field | Synthetic value | Why it matters |
|---|---|---|
| Subject ID | SYNTH-001 | No name, no document number, ever, in demo |
| Customer type | Individual, retail | Baseline risk tier: standard at onboarding |
| Stated occupation | Self-employed retail vendor (invented) | Expected activity: modest, regular, mostly non-cash |
| Expected monthly activity | ~US$3,000–5,000, card/transfer heavy | Actual cash volume is ~10× expected |
| Account age | 14 months, previously quiet | Dormant-to-active shift is itself an indicator |
| Prior alerts | 0 | First alert cluster; no prior disposition to anchor on |
| Geography | Two branches, same metro area (unnamed) | Branch-hopping under threshold = structuring indicator |
| Beneficial owner / linked parties | None recorded (synthetic gap) | Open gap flagged for EDD, not assumed away |
| Source of funds on file | "Business income," undocumented | Statement ≠ evidence; pack separates the two |

Agent rule shown in demo: **verified facts, customer statements, and open gaps are three
separate lists** in the evidence pack. The agent never upgrades a statement to a fact.

## 3. Transaction timeline (synthetic, 9 days)

All amounts USD, invented. Threshold reference: US$10,000 cash-reporting threshold (public,
US CTR practice); in a DR deployment the institution's own Ley 155-17 cash-reporting parameters
apply and are configured by the institution, not hard-coded by RPG.

| Day | Event (synthetic) | Amount | Indicator fired |
|---|---|---|---|
| 1 | Cash deposit, Branch A | 9,800 | Just under threshold |
| 2 | Cash deposit, Branch B | 9,700 | Just under threshold + branch change |
| 3 | Cash deposit, Branch A | 9,900 | Third sub-threshold in 72h; cumulative 29,400 |
| 4 | — no activity — | — | Pause after alert threshold crossed |
| 5 | Casino cash-in (buy-in, chips) | 25,000 | Large cash placement, gaming venue |
| 5 | Recorded gaming play | ~200 | Minimal play: <1% of buy-in wagered |
| 5 | Casino cash-out, same day | 24,800 | 99.2% returned; presented as winnings |
| 6 | Cash-out proceeds deposited, Branch B | 24,800 | "Winnings" explanation enters bank record |
| 7 | Outbound wire to third party (unnamed) | 23,500 | Rapid movement out; ~95% of deposit gone in 24h |
| 8–9 | Two small card purchases, normal pattern | 42 / 118 | Account returns to quiet baseline |

Totals for the pack: sub-threshold cash in **29,400**; casino cycle **25,000 → 24,800**;
net retained in account after wire ≈ **1,300 + prior balance**. The agent computes these;
the analyst verifies them against source records before any disposition.

What the timeline proves and does not prove:
- **Proves (as a pattern):** amounts cluster under a reporting threshold, across branches,
  in a short window; casino value in ≈ value out with negligible play; funds exit quickly.
- **Does not prove:** intent, crime, or the true source of the cash. Structuring requires
  intent to evade, which is a human/legal determination. The pack says "consistent with
  structuring and minimal-play typologies," never "the customer structured."

## 4. Fraud / AML risk score and indicators (fixture)

Demo score: **82 / 100 — escalate for human review** (fixture rule-score, labeled as such
on screen; not a trained model, no accuracy claim). Every point is explainable — the analyst
sees the table, not just the number.

| # | Indicator | Evidence in case | Weight |
|---|---|---|---|
| 1 | Sub-threshold clustering | 3 deposits, 97–99% of threshold, 72h | +25 |
| 2 | Branch dispersion | 2 branches, alternating | +10 |
| 3 | Velocity vs. profile | ~10× expected monthly activity in 9 days | +15 |
| 4 | Minimal-play ratio | Play <1% of 25,000 buy-in | +20 |
| 5 | Rapid pass-through | 95% wired out within 24h of deposit | +12 |
| 6 | Dormant-to-active shift | Quiet 14 months → burst | +5 |
| 7 | Undocumented source of funds | Statement only, no documents | +5 |
| 8 | Screening hits (sanctions/PEP) | None — see §5 | 0 |
| 9 | Prior alerts / adverse history | None on file | −5 |
| 10 | Explained portion | None documented yet | −5 |
| | **Total (capped 0–100)** | | **82** |

Bands shown in demo: 0–39 close-with-reason candidate · 40–69 EDD / request documents ·
70–100 escalate + draft narrative. Bands are institution-configurable; RPG does not set
an institution's risk appetite. In a pilot, weights are tuned on the institution's own
redacted alert history, inside their walls — public datasets (e.g., PaySim, IEEE-CIS)
are for demo/training only, never presented as client results.

Contrast case (CASE-CASH-004, explained cash): same machinery, documented source
(synthetic vehicle invoice), score lands in the close-with-reason band, cash report still
drafted. Showing one escalate + one explained-close in the demo proves the tool is not
an "always accuse" machine — that contrast is what compliance officers trust.

## 5. KYC screening record (Watchman + OpenSanctions)

Run at alert triage, logged in the pack. Demo uses synthetic subject data; results below
are the *expected demo fixture outcomes*, labeled as such until the Watchman step is wired
(GitHub issue #1) and run for real against the synthetic names.

| Check | Tool | Scope | Demo fixture result | Logged fields |
|---|---|---|---|---|
| Sanctions screening | **Watchman** (open-source, Apache-2.0, self-hosted, private network only — its API is unauthenticated, never expose it) | OFAC, EU, UK, UN, FinCEN 311 lists | No match above threshold | List set + version, query time, name variants tried, top score, human disposition |
| PEP + sanctions enrichment | **OpenSanctions** API (2,000 credits on hand; key via secure vault/env only, never in repo/chat/Slack) | PEP, sanctions, wanted, debarment datasets | No PEP match (fixture) | Credits consumed per screen, dataset, score, disposition |
| ID verification | Partner IDV (e.g., Didit/SEON class) — **not built by RPG** | Document + selfie/liveness at onboarding/EDD refresh | Out of demo scope; shown as integration point | Partner reference ID only; no document images in RPG layer |
| PII storage | **Databunker** — later, real-pilot layer only | Tokenized PII/KYC vault, audit | Not in synthetic demo (no PII to vault) | — |

Rules the demo states out loud:
- A screening **non-hit does not clear the case** — it removes one risk factor (indicator #8 = 0);
  the transaction pattern still escalates.
- A screening **hit does not decide the case** — fuzzy name matches (especially Spanish-language
  name variants) go to a human for true/false-positive disposition, logged with rationale.
- Freeze/report duties on a true sanctions match (e.g., Ley 155-17 art. 82–83 UN-list duties)
  are the institution's legal obligations, executed by its officers — the agent surfaces and
  logs, it never freezes or files.
- Every screen is reconstructable: who/what queried, when, which list version, what score,
  who dispositioned it. That log is the audit product.

## 6. Evidence pack (what the agent assembles)

1. **Chronology** — §3 timeline, each row linked to its source record ID (synthetic IDs in demo).
2. **KYC snapshot** — §2, with verified / stated / gap separation.
3. **Score breakdown** — §4 table, rule version stamped.
4. **Screening record** — §5, list versions and dispositions.
5. **Typology mapping** — structuring + casino minimal-play + rapid pass-through, each mapped
   to the specific transactions that match it, and what would *disconfirm* each mapping.
6. **Prior activity baseline** — 14-month quiet history vs. 9-day burst (chart in UI demo).
7. **Open questions for EDD** — source of the 29,400 cash; casino visit purpose; wire
   beneficiary relationship; beneficial owner; expected-activity update.
8. **Draft narrative** — §7 outline, clearly watermarked DRAFT.
9. **Disposition checklist** — analyst recommendation, officer decision, dates, next review.

Analyst time claim, honest version: pack assembly is the slow manual part today; the demo
shows assembly in minutes on synthetic data. Any time-saved number stays a labeled fixture
target until measured against a manual baseline on the same cases in a pilot.

## 7. ROS / SAR narrative draft — outline only

Draft for officer edit; **never filed by the agent**. DR path: ROS to the UAF within
5 business days of the institution's determination (Ley 155-17 practice as noted in one-pager);
US path: SAR under BSA timelines. The institution's officer owns the filing decision and clock.

- **Who:** subject SYNTH-001 (real filing: full identifiers from institution KYC), occupation,
  account, linked parties — or "none identified" if still a gap.
- **What:** 3 sub-threshold cash deposits totaling 29,400 over 3 days at 2 branches; 25,000
  casino buy-in with ~200 play and 24,800 same-day cash-out; 24,800 deposited as winnings;
  23,500 wired out next day.
- **When:** Day 1–7 chronology (§3), alert date, review date.
- **Where:** branches/venue types (real filing: institution's own location data).
- **Why suspicious:** pattern consistent with structuring and minimal-play typologies;
  activity inconsistent with stated occupation/expected activity; source of funds undocumented;
  no apparent lawful explanation *identified as of drafting* — with EDD requests and any
  customer explanation recorded verbatim, attributed as customer statement.
- **Screening:** Watchman/OpenSanctions results and dispositions (§5).
- **Attachments:** chronology, transaction records, screening log, EDD correspondence.
- **Filer block:** analyst preparer, officer approver, dates — human signatures only.

Language rule: factual, no accusation of a predicate crime, no legal conclusion on intent.
ES version generated from the same structured facts (not free-translated prose), so EN/ES
narratives cannot drift apart.

## 8. Human decision + audit trail

Decision options presented to the officer (agent recommends #1, officer may choose any):

1. **Escalate + EDD:** request source-of-funds documents and wire-beneficiary explanation;
   hold narrative draft pending response; set review date inside the ROS clock.
2. **File ROS/SAR now** on current facts (officer determination), EDD in parallel.
3. **Close with written reason** — only if documented explanation arrives and is verified;
   reason recorded, cash-reporting obligations still assessed separately.
4. **Return to analyst** with specific gaps to fill.

Explicitly not options: auto-close, auto-file, auto-freeze, tipping off the customer,
logging in with client banking credentials, agent giving legal advice.

Audit trail (every row: actor, role, timestamp, before/after, rule/model version, rationale):

| Step | Actor | Action logged |
|---|---|---|
| Alert ingest | System | Alert IDs, typology, raw amounts, ingest time |
| Screening | Agent (Watchman/OpenSanctions) | List versions, query, score, credits used |
| Scoring | Agent | Indicator table, rule version, total 82 |
| Pack assembly | Agent | Sources linked, draft narrative version |
| Recommendation | Named analyst | Escalate/EDD recommendation + rationale |
| Decision | Compliance officer | Approve / edit / return / close + rationale |
| Filing (if any) | Officer, institution channel | Filed by human; agent records reference only |

## 9. 90-second YC demo script

Setup line (before timer): *"Everything you will see is synthetic data, running locally.
No internet, no client data, no filing. Watch where the agent stops."*

### EN (90 seconds)

| Time | On screen | Say |
|---|---|---|
| 0:00–0:10 | Alert queue, one case highlighted | "A bank analyst starts the day with hundreds of alerts. This one: three cash deposits, 9,800, 9,700, 9,900 — just under the reporting threshold, two branches, three days." |
| 0:10–0:25 | Timeline builds (§3) | "Then 25,000 into a casino, 200 of play, 24,800 back out as 'winnings,' wired away the next day. Structuring plus minimal play — the classic layering pattern. I spent 8 years catching this by hand." |
| 0:25–0:40 | Screening panel (§5) | "The agent screens sanctions locally with Watchman and PEP via OpenSanctions, logs list versions and scores. No hit — and it says so, without clearing the case." |
| 0:40–0:55 | Score breakdown (§4) | "Risk score 82, and every point is explained — clustering, velocity, minimal-play ratio, pass-through. No black box a regulator would reject." |
| 0:55–1:10 | Evidence pack + draft (§6–7) | "Evidence pack and a ROS narrative draft, in English and Spanish, facts separated from customer statements and gaps." |
| 1:10–1:25 | Decision screen, agent stops | "And here it stops. Analyst recommends, compliance officer decides. No auto-close, no auto-file. It runs inside the bank's walls — air-gapped — because banks can't send this data to a public AI." |
| 1:25–1:30 | Close | "Bilingual, self-hosted, human-in-the-loop compliance agents for LatAm and US institutions. That's RPG." |

### ES (90 segundos)

| Tiempo | En pantalla | Decir |
|---|---|---|
| 0:00–0:10 | Cola de alertas, un caso resaltado | "Un analista bancario empieza el día con cientos de alertas. Esta: tres depósitos en efectivo, 9,800, 9,700, 9,900 — justo debajo del umbral de reporte, dos sucursales, tres días." |
| 0:10–0:25 | Línea de tiempo (§3) | "Luego 25,000 a un casino, 200 de juego, 24,800 de vuelta como 'ganancias', transferidos al día siguiente. Estructuración más juego mínimo: el patrón clásico de estratificación. Pasé 8 años detectando esto a mano." |
| 0:25–0:40 | Panel de screening (§5) | "El agente verifica sanciones localmente con Watchman y PEP vía OpenSanctions, registrando versiones de listas y puntuaciones. Sin coincidencias — y lo dice, sin cerrar el caso." |
| 0:40–0:55 | Desglose de puntuación (§4) | "Puntuación de riesgo 82, y cada punto está explicado: agrupamiento, velocidad, juego mínimo, salida rápida. Nada de caja negra que un regulador rechace." |
| 0:55–1:10 | Paquete de evidencia + borrador (§6–7) | "Paquete de evidencia y borrador de narrativa ROS, en inglés y español, hechos separados de declaraciones del cliente y vacíos." |
| 1:10–1:25 | Pantalla de decisión, el agente se detiene | "Y aquí se detiene. El analista recomienda, el oficial de cumplimiento decide. Sin cierre automático, sin reporte automático. Corre dentro de las paredes del banco — aislado de internet — porque los bancos no pueden enviar estos datos a una IA pública." |
| 1:25–1:30 | Cierre | "Agentes de cumplimiento bilingües, autoalojados, con humano en el ciclo, para instituciones de LatAm y EE. UU. Eso es RPG." |

Demo honesty rules: say "synthetic" before the timer; never present the fixture score or
fixture screening result as measured performance; if Watchman/OpenSanctions are not yet
wired live, say "screening step shown as fixture, wiring is issue #1/#2" — #skeptic standard.

## 10. What this case does not claim

- Not a real customer, client, bank, casino, pilot, or result.
- Score 82 is a fixture rule-score, not model accuracy, not a fraud probability.
- Screening results are fixtures until Watchman (issue #1) and OpenSanctions PEP (issue #2)
  run live against the synthetic subject and the log is shown.
- No SOC 2 / FedRAMP claimed; EIN pending disclosed in one-pager; US bank onboarding later.
- Regulatory references (Ley 155-17 ROS timing, BSA SAR, US$10,000 threshold) are demo-level
  summaries — verify against current law/institution policy before any external use.
- Next build steps: wire Watchman screening log → OpenSanctions PEP with credit logging →
  UI timeline/score views → measure pack-assembly time vs. manual baseline on these same
  synthetic cases → #skeptic review before anything leaves the repo.

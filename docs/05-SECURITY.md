> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Security
- Auth method: Demo: none (local synthetic CLI, no accounts). Pilot: named users, least privilege, client-approved auth (SSO where client requires); Watchman has no auth by design, so private-network-only is the control.
- Roles + what each can touch: Analyst — view queue, edit evidence/draft, recommend disposition. Compliance/BSA officer — approve/edit/return, final decision. Admin — config/users, no disposition override without audit. Agent — drafts/recommends only, cannot close, file, or freeze.
- Secrets: where stored, rotation: Secure vault/environment only (`OPENSANCTIONS_API_KEY` etc.), never chat/Slack/git/tickets. Rotate on personnel/vendor change or suspected exposure; revoke first in incident.
- Never: client banking credentials, secrets in chat, service keys in frontend. Also never: auto-close/auto-file/auto-freeze, legal advice, tipping-off customer text, public exposure of Watchman, production PII to LLM without written client approval + DPA.
- RLS / API authorization checks: Every API checks role + case ownership server-side; never trust client. If Supabase/Postgres used in a pilot: RLS on all tables, service key server-only. Screening reconstructability required: list set, query, time, score, human disposition — bare "no hit" is not a completed screen.
- Privacy / data retention: Synthetic demo deletable on request. Pilot redacted first; real PII only after MSA/NDA/DPA + security review; Databunker vault later for real-data pilot. Retention per DPA/law (see 04-DATABASE). No SOC 2 Type II/FedRAMP/clearance claimed; EIN pending disclosed for US onboarding.

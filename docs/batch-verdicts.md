# Batch verdicts, issues #1-6

Internal. 25 Dec 2026. Not legal advice. No outreach. No YC submit.

## #1 Watchman screening step

CLEAR for the internal screening step.

- Evidence: independent re-run at 12:44 PM America/Manaus. Watchman v1.7.1 on `127.0.0.1:8084`. Control 1.0. 11 queries. 0 hits at 0.80. Highest 0.526. PEP off. 0 credits. CI on PR #7 was already green. Duplicate PRs #8 and #9 stay open until Rigoberto picks one.
- Owner: #kotal leads. Build/#demo ran it.
- Next step: Rigoberto reviews [PR #7](https://github.com/rigopablog/rpg-compliance-demo/pull/7). Do not merge until he says so.

Limits: name-only queries, demo-role dispositions, repo currently public.

## #2 OpenSanctions PEP

NOT CLEAR

- Missing: `OPENSANCTIONS_API_KEY` in the vault or environment. Live PEP scores. Rechecked credit balance.
- Ask: put the key in the vault only. Do not paste it in Slack. Then re-run `python3 scripts/screen_pep.py`.

Evidence that does exist: script reads the key from the environment, hides it from logs, and records 0 credits when the key is absent. Unauthenticated match call returned HTTP 401.

## #3 One-pager

CLEAR as an internal EN/ES draft only.

- Evidence: `docs/one-pager.md`
- Owner: #content
- Next step: Rigoberto reviews before any external use.

## #4 Security packet

NOT CLEAR for a buyer packet. CLEAR as an internal planned-design draft.

- Evidence: `docs/security-packet.md`. Watchman bind checked. PEP live run blocked. LLM vendor not chosen. SOC 2 absent. Repo reported public.
- Owner: #compliance / #qa
- Next step: Rigoberto decides repo visibility and reviews the packet internally.

## #5 Pilot LOI

NOT CLEAR

- Missing: Rigoberto approval to contact anyone. A real buyer reply. A filled legal name.
- Ask: keep outreach held. `docs/pilot-loi-draft.md` stays unsent.

## #6 YC draft

NOT CLEAR

- Missing: company name, location, founder facts, live form check, Rigoberto review.
- Ask: fill those blanks before any YC submit. `docs/yc-application-draft.md` is not submitted.

## Batch next step

Rigoberto reviews PR #7 and the drafts in this branch. Keep the repo-visibility question open. Keep outreach and YC submit held. Put the OpenSanctions key in the vault if PEP should run.

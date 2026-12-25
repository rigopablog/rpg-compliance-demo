> Internal — Dec 25, 2026. Synthetic data only. Not for external use without Rigoberto approval. No outreach sent.

# Design
- Brand colors: Not yet finalized — do not invent. Direction from RPG site work: clean, Apple-style, light, not vibe-coded. Final palette to be set from rpgdevelopment.com redesign assets before external demo.
- Fonts: Not yet finalized. Use system sans stack in demo (fast, accessible); confirm brand font before client-facing build.
- Components / UI kit: No UI kit chosen yet. Demo is currently CLI (`demo/triage.py`) + JSON cases. Planned screens: alert queue, case evidence pack, screening record, narrative draft editor, audit log, officer approve/edit/return. Keep components simple, data-dense, analyst-first.
- Reference apps / screenshots: None approved yet. Needed: Atlas/Stockroom screenshots for site; compliance demo screenshots only from synthetic cases. Never screenshot real client data.
- Mobile / desktop priority: Desktop-first (analyst workstation). Responsive read-only review on mobile later; no mobile-first build.
- Language(s): EN / ES throughout — UI, evidence pack, narrative draft, customer-facing scripts. Customer text never reveals a report is under review (tipping-off) and never exposes internal thresholds.
- Accessibility: Keyboard navigable queue/decision actions, visible focus, sufficient contrast, status not by color alone (label + icon/text), timestamps with timezone, plain-language summaries in EN/ES.

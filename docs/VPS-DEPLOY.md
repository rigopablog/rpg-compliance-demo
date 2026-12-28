# VPS deploy (internal, Rigoberto only)
1. VPS: Docker + Compose, 4GB+ RAM, 10GB+ disk, firewall default deny.
2. Clone this repo + checkmarble/marble on VPS. Fill .env on VPS only
   (names in .env.example), never commit values.
3. Watchman: `docker compose up -d watchman` — bound 127.0.0.1:8084,
   unauthenticated API, NEVER expose publicly / no public port / no proxy route.
4. Marble: its own compose, private bind; set MARBLE_BASE_URL to private
   address, MARBLE_API_KEY + MARBLE_SCENARIO_ID from Marble UI into VPS env.
5. Any demo UI: reverse proxy (Caddy/Nginx) + HTTPS + basic/OIDC auth,
   rate limit. No UI without auth.
6. Backups: Marble Postgres volume daily pg_dump, encrypted, off-VPS copy,
   test restore. Watchman stateless, no backup.
7. Updates: pin images before prod, `docker compose pull` in maintenance
   window, check healthchecks, rollback = previous image tag.
8. Logs/audit: keep decision audit log, no real PII in demo; real data only
   in client-walled pilot with Databunker layer.

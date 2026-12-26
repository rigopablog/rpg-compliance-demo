#!/usr/bin/env python3
"""Local Spanish demo. Binds to localhost. Human decides. Nothing is filed."""

from __future__ import annotations

import csv
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.kyc import idv_partner_status, pep_screen, screen_name, utc_now, watchman_status  # noqa: E402

HOST = "127.0.0.1"
PORT = 8765
STATIC = ROOT / "demo" / "static"
AUDIT_PATH = ROOT / "results" / "audit-log.jsonl"
DECISIONS: dict[str, dict] = {}


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def load_review(per_bucket: int = 8) -> list[dict]:
    path = ROOT / "data" / "review-queue.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    picked: list[dict] = []
    for source in ("paysim", "ieee-cis"):
        for label in ("fraud", "non-fraud"):
            bucket = [row for row in rows if row.get("source") == source and row.get("label") == label]
            reverse = label == "fraud"
            bucket.sort(key=lambda row: float(row.get("fraudScore") or 0), reverse=reverse)
            picked.extend(bucket[:per_bucket])
    return picked


def append_audit(event: dict) -> None:
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")


def case_payload(case: dict) -> dict:
    screening = screen_name(case["partyName"], case["partyType"])
    pep = pep_screen(case["partyName"])
    return {
        **case,
        "screening": screening,
        "pep": pep,
        "idv": idv_partner_status(),
        "decision": DECISIONS.get(case["id"]),
        "filing": "none",
        "freeze": "none",
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A003
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, payload) -> None:
        self._send(code, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/estado":
            self._json(
                200,
                {
                    "idioma": "es",
                    "airgap": True,
                    "bind": f"{HOST}:{PORT}",
                    "watchman": watchman_status(),
                    "idv": idv_partner_status(),
                    "metricas": load_json(ROOT / "results" / "fraud-metrics.json", {}),
                    "casos": load_json(ROOT / "demo" / "cases.json", []),
                    "cola": load_review(),
                    "decisiones": DECISIONS,
                },
            )
            return
        if path.startswith("/api/caso/"):
            case_id = path.rsplit("/", 1)[-1]
            cases = {row["id"]: row for row in load_json(ROOT / "demo" / "cases.json", [])}
            if case_id not in cases:
                self._json(404, {"error": "caso no encontrado"})
                return
            self._json(200, case_payload(cases[case_id]))
            return
        if path in {"/", "/index.html"}:
            target = STATIC / "index.html"
        else:
            target = (STATIC / path.lstrip("/")).resolve()
            if STATIC.resolve() not in target.parents:
                self._json(404, {"error": "no encontrado"})
                return
        if not target.exists() or not target.is_file():
            self._json(404, {"error": "no encontrado"})
            return
        content_type = "text/html; charset=utf-8"
        if target.suffix == ".js":
            content_type = "application/javascript; charset=utf-8"
        elif target.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        self._send(200, target.read_bytes(), content_type)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._json(400, {"error": "JSON invalido"})
            return
        if path != "/api/decidir":
            self._json(404, {"error": "no encontrado"})
            return
        role = payload.get("role")
        action = payload.get("action")
        reason = (payload.get("reason") or "").strip()
        case_id = payload.get("caseId")
        if role == "agent":
            self._json(403, {"error": "El agente no cierra, no presenta y no congela."})
            return
        if role not in {"analyst", "officer"}:
            self._json(400, {"error": "Rol invalido"})
            return
        if action not in {"recomendar_escalar", "recomendar_cerrar", "aprobar", "devolver"}:
            self._json(400, {"error": "Accion invalida"})
            return
        if role == "analyst" and action not in {"recomendar_escalar", "recomendar_cerrar"}:
            self._json(403, {"error": "El analista recomienda. El oficial decide."})
            return
        if role == "officer" and action not in {"aprobar", "devolver"}:
            self._json(403, {"error": "El oficial aprueba o devuelve."})
            return
        if not reason:
            self._json(400, {"error": "Hace falta un motivo escrito."})
            return
        record = {
            "at": utc_now(),
            "caseId": case_id,
            "role": role,
            "action": action,
            "reason": reason,
            "filing": "none",
            "freeze": "none",
        }
        DECISIONS[case_id] = record
        append_audit(record)
        self._json(200, record)


def main() -> None:
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Demo local en http://{HOST}:{PORT}  (solo localhost, datos publicos/sinteticos)")
    httpd.serve_forever()


if __name__ == "__main__":
    main()

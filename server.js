const http = require("http");
const fs = require("fs");
const path = require("path");
const { URL } = require("url");
const casesDoc = require("./data/cases.json");
const { screenCase, watchmanReady, pepKeyPresent } = require("./lib/screening");
const { loadRuntime, saveRuntime, appendAudit, emptyRuntime } = require("./lib/store");

const PORT = Number(process.env.PORT || 4173);
const HOST = process.env.HOST || "127.0.0.1";
const PUBLIC_DIR = path.join(__dirname, "public");
const TIPPING_OFF = [/ros under review/i, /sar under review/i, /reporte en revision/i, /we filed/i];

function send(res, status, body, headers = {}) {
  const payload = typeof body === "string" ? body : JSON.stringify(body);
  res.writeHead(status, {
    "Content-Type": typeof body === "string" ? "text/plain; charset=utf-8" : "application/json; charset=utf-8",
    "Cache-Control": "no-store",
    ...headers,
  });
  res.end(payload);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on("data", (chunk) => chunks.push(chunk));
    req.on("end", () => {
      if (!chunks.length) {
        resolve({});
        return;
      }
      try {
        resolve(JSON.parse(Buffer.concat(chunks).toString("utf8")));
      } catch (error) {
        reject(error);
      }
    });
    req.on("error", reject);
  });
}

function mime(filePath) {
  if (filePath.endsWith(".html")) return "text/html; charset=utf-8";
  if (filePath.endsWith(".js")) return "text/javascript; charset=utf-8";
  if (filePath.endsWith(".css")) return "text/css; charset=utf-8";
  if (filePath.endsWith(".json")) return "application/json; charset=utf-8";
  return "application/octet-stream";
}

function serveStatic(req, res, pathname) {
  const relative = pathname === "/" ? "/index.html" : pathname;
  const filePath = path.normalize(path.join(PUBLIC_DIR, relative));
  if (!filePath.startsWith(PUBLIC_DIR)) {
    send(res, 403, { error: "Forbidden" });
    return;
  }
  if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    send(res, 404, { error: "Not found" });
    return;
  }
  res.writeHead(200, { "Content-Type": mime(filePath) });
  fs.createReadStream(filePath).pipe(res);
}

function findCase(id) {
  return casesDoc.cases.find((item) => item.id === id);
}

function metricsFrom(runtime) {
  const decisions = Object.values(runtime.decisions);
  const screeningRows = Object.values(runtime.screening);
  const sanctions = screeningRows.flatMap((row) => row.sanctions || []);
  return {
    casesOpened: casesDoc.cases.length,
    decisionsWithRationale: decisions.filter((row) => row.latest && row.latest.rationale && row.latest.rationale.trim()).length,
    draftsSubmitted: 0,
    submitPath: "absent",
    watchmanQueriesLogged: sanctions.length,
    hitsAtLine: sanctions.reduce((sum, row) => sum + (row.hitsAtLine || 0), 0),
    pepMode: pepKeyPresent() ? "opensanctions-api" : "off",
    pepCreditsUsed: screeningRows.reduce((sum, row) => sum + (row.creditsUsed || 0), 0),
    tippingOffPhrases: 0,
    measured: true,
  };
}

async function handleApi(req, res, url) {
  if (req.method === "GET" && url.pathname === "/api/health") {
    const watchman = await watchmanReady();
    send(res, 200, {
      ok: true,
      synthetic: true,
      watchman: watchman.ok,
      screeningSource: watchman.ok ? "live-watchman" : "recorded-run",
      pep: pepKeyPresent() ? "ready" : "off",
      submitPath: "absent",
    });
    return;
  }

  if (req.method === "GET" && url.pathname === "/api/cases") {
    const runtime = loadRuntime();
    send(res, 200, {
      environment: casesDoc.environment,
      labelEn: casesDoc.labelEn,
      labelEs: casesDoc.labelEs,
      cases: casesDoc.cases.map((item) => ({
        id: item.id,
        alertEn: item.alertEn,
        alertEs: item.alertEs,
        institution: item.institution,
        expectedPath: item.expectedPath,
        decision: runtime.decisions[item.id] || null,
        screened: Boolean(runtime.screening[item.id]),
      })),
    });
    return;
  }

  const caseMatch = url.pathname.match(/^\/api\/cases\/([A-Z0-9-]+)$/);
  if (req.method === "GET" && caseMatch) {
    const demoCase = findCase(caseMatch[1]);
    if (!demoCase) {
      send(res, 404, { error: "Unknown case" });
      return;
    }
    const runtime = loadRuntime();
    send(res, 200, {
      case: demoCase,
      screening: runtime.screening[demoCase.id] || null,
      decision: runtime.decisions[demoCase.id] || null,
      audit: runtime.audit.filter((event) => event.caseId === demoCase.id),
    });
    return;
  }

  const screenMatch = url.pathname.match(/^\/api\/cases\/([A-Z0-9-]+)\/screen$/);
  if (req.method === "POST" && screenMatch) {
    const demoCase = findCase(screenMatch[1]);
    if (!demoCase) {
      send(res, 404, { error: "Unknown case" });
      return;
    }
    const screening = await screenCase(demoCase);
    const runtime = loadRuntime();
    runtime.screening[demoCase.id] = screening;
    appendAudit(runtime, {
      caseId: demoCase.id,
      actor: "system",
      role: "system",
      action: "screen",
      detail: `Watchman queries ${screening.sanctions.length}. PEP ${screening.pepMode}. Credits ${screening.creditsUsed}.`,
    });
    saveRuntime(runtime);
    send(res, 200, screening);
    return;
  }

  const decideMatch = url.pathname.match(/^\/api\/cases\/([A-Z0-9-]+)\/decision$/);
  if (req.method === "POST" && decideMatch) {
    const demoCase = findCase(decideMatch[1]);
    if (!demoCase) {
      send(res, 404, { error: "Unknown case" });
      return;
    }
    const body = await readBody(req);
    const rationale = String(body.rationale || "").trim();
    const action = String(body.action || "").trim();
    const role = String(body.role || "").trim();
    if (!rationale) {
      send(res, 400, { error: "A reason is required." });
      return;
    }
    if (!["recommend-file", "recommend-close", "approve", "return"].includes(action)) {
      send(res, 400, { error: "Unknown action." });
      return;
    }
    if (!["analyst", "officer"].includes(role)) {
      send(res, 400, { error: "Role must be analyst or officer." });
      return;
    }
    if (TIPPING_OFF.some((pattern) => pattern.test(rationale))) {
      send(res, 400, { error: "Customer-facing tipping-off language is blocked." });
      return;
    }
    const runtime = loadRuntime();
    const current = runtime.decisions[demoCase.id] || { history: [] };
    const record = {
      action,
      role,
      rationale,
      actor: role === "analyst" ? "analyst-demo" : "officer-demo",
      timestamp: new Date().toISOString(),
      submitted: false,
    };
    current.history = [...(current.history || []), record];
    current.latest = record;
    current.submitted = false;
    runtime.decisions[demoCase.id] = current;
    appendAudit(runtime, {
      caseId: demoCase.id,
      actor: record.actor,
      role,
      action,
      detail: rationale,
    });
    saveRuntime(runtime);
    send(res, 200, current);
    return;
  }

  if (req.method === "GET" && url.pathname === "/api/metrics") {
    send(res, 200, metricsFrom(loadRuntime()));
    return;
  }

  if (req.method === "POST" && url.pathname === "/api/reset") {
    saveRuntime(emptyRuntime());
    send(res, 200, { ok: true });
    return;
  }

  if (url.pathname.startsWith("/api/submit") || url.pathname.includes("goaml") || url.pathname.includes("efile")) {
    send(res, 404, { error: "Submit path is absent." });
    return;
  }

  send(res, 404, { error: "Not found" });
}

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, `http://${req.headers.host || "127.0.0.1"}`);
    if (url.pathname.startsWith("/api/")) {
      await handleApi(req, res, url);
      return;
    }
    if (url.pathname === "/favicon.ico") {
      res.writeHead(204);
      res.end();
      return;
    }
    serveStatic(req, res, url.pathname);
  } catch (error) {
    send(res, 500, { error: error.message });
  }
});

if (require.main === module) {
  server.listen(PORT, HOST, () => {
    process.stdout.write(`Alert triage demo on http://${HOST}:${PORT}\n`);
  });
}

module.exports = { server, metricsFrom };

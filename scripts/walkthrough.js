const casesDoc = require("../data/cases.json");
const { screenCase, watchmanReady, pepKeyPresent } = require("../lib/screening");
const { saveRuntime, emptyRuntime, appendAudit } = require("../lib/store");

const decisions = {
  "CASE-STR-001": [
    { role: "analyst", action: "recommend-file", rationale: "Repeated cash under the line, source unverified." },
    { role: "officer", action: "approve", rationale: "Draft ROS approved for internal record only. Not submitted." },
  ],
  "CASE-MIN-002": [
    { role: "analyst", action: "recommend-file", rationale: "Large cash, minimal play, source unverified. Cash report stays separate." },
    { role: "officer", action: "approve", rationale: "Draft ROS approved. Cash report kept on its own track. Not submitted." },
  ],
  "CASE-FUN-003": [
    { role: "analyst", action: "recommend-file", rationale: "Funnel pattern, invoices missing, counterparty unexplained." },
    { role: "officer", action: "return", rationale: "Returned. Wire beneficiary address was blank." },
    { role: "analyst", action: "recommend-file", rationale: "Address gap filled from the synthetic KYC file." },
    { role: "officer", action: "approve", rationale: "Completed draft approved for internal record only. Not submitted." },
  ],
  "CASE-CASH-004": [
    { role: "analyst", action: "recommend-close", rationale: "Invoice and sales book match the dealer profile." },
    { role: "officer", action: "approve", rationale: "Close approved. Cash-report draft kept. Nothing submitted." },
  ],
  "CASE-PEP-005": [
    { role: "analyst", action: "recommend-close", rationale: "Possible PEP flag, no unusual transaction or attempt. Status alone is not a ROS." },
    { role: "officer", action: "approve", rationale: "Close approved. KYC record kept. Nothing submitted." },
  ],
};

async function main() {
  const ready = await watchmanReady();
  if (!ready.ok) {
    throw new Error("Watchman is not ready");
  }

  const runtime = emptyRuntime();
  const started = Date.now();

  for (const demoCase of casesDoc.cases) {
    const screening = await screenCase(demoCase);
    runtime.screening[demoCase.id] = screening;
    appendAudit(runtime, {
      caseId: demoCase.id,
      actor: "system",
      role: "system",
      action: "screen",
      detail: `Watchman queries ${screening.sanctions.length}. PEP ${screening.pepMode}. Credits ${screening.creditsUsed}.`,
    });

    for (const step of decisions[demoCase.id]) {
      const record = {
        ...step,
        actor: step.role === "analyst" ? "analyst-demo" : "officer-demo",
        timestamp: new Date().toISOString(),
        submitted: false,
      };
      const current = runtime.decisions[demoCase.id] || { history: [] };
      current.history.push(record);
      current.latest = record;
      current.submitted = false;
      runtime.decisions[demoCase.id] = current;
      appendAudit(runtime, {
        caseId: demoCase.id,
        actor: record.actor,
        role: record.role,
        action: record.action,
        detail: record.rationale,
      });
    }
  }

  saveRuntime(runtime);

  const sanctions = Object.values(runtime.screening).flatMap((row) => row.sanctions);
  const report = {
    measuredAt: new Date().toISOString(),
    elapsedMs: Date.now() - started,
    engine: ready.info.version,
    lists: ready.info.lists,
    listHashes: ready.info.listHashes,
    pepMode: pepKeyPresent() ? "opensanctions-api" : "off",
    pepCreditsUsed: Object.values(runtime.screening).reduce((sum, row) => sum + row.creditsUsed, 0),
    casesOpened: casesDoc.cases.length,
    watchmanQueriesLogged: sanctions.length,
    hitsAtLine: sanctions.reduce((sum, row) => sum + row.hitsAtLine, 0),
    highestScore: Math.max(...sanctions.map((row) => row.topScore)),
    decisionsWithRationale: Object.keys(runtime.decisions).length,
    draftsSubmitted: 0,
    queries: sanctions,
  };

  process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});

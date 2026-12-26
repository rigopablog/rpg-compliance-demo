const { describe, it, before, after } = require("node:test");
const assert = require("node:assert/strict");
const { server } = require("../server");
const { saveRuntime, emptyRuntime } = require("../lib/store");

let base;

before(async () => {
  saveRuntime(emptyRuntime());
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  base = `http://127.0.0.1:${address.port}`;
});

after(async () => {
  await new Promise((resolve) => server.close(resolve));
  saveRuntime(emptyRuntime());
});

async function json(path, options) {
  const response = await fetch(`${base}${path}`, options);
  const body = await response.json();
  return { response, body };
}

describe("synthetic triage controls", () => {
  it("lists five synthetic cases and keeps submit absent", async () => {
    const health = await json("/api/health");
    assert.equal(health.body.submitPath, "absent");
    const cases = await json("/api/cases");
    assert.equal(cases.body.cases.length, 5);
    const submit = await fetch(`${base}/api/submit`, { method: "POST" });
    assert.equal(submit.status, 404);
  });

  it("refuses a decision without a reason", async () => {
    const result = await json("/api/cases/CASE-STR-001/decision", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role: "analyst", action: "recommend-file", rationale: "   " }),
    });
    assert.equal(result.response.status, 400);
  });

  it("blocks tipping-off language", async () => {
    const result = await json("/api/cases/CASE-STR-001/decision", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        role: "analyst",
        action: "recommend-file",
        rationale: "Tell the customer a ROS under review exists.",
      }),
    });
    assert.equal(result.response.status, 400);
  });

  it("counts a saved decision in measured metrics", async () => {
    await json("/api/cases/CASE-MIN-002/decision", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        role: "analyst",
        action: "recommend-file",
        rationale: "Large cash, minimal play, source unverified.",
      }),
    });
    const metrics = await json("/api/metrics");
    assert.equal(metrics.body.decisionsWithRationale, 1);
    assert.equal(metrics.body.draftsSubmitted, 0);
  });

  it("saves a reasoned analyst recommendation and never marks it submitted", async () => {
    const result = await json("/api/cases/CASE-STR-001/decision", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        role: "analyst",
        action: "recommend-file",
        rationale: "Repeated cash under the line, source unverified.",
      }),
    });
    assert.equal(result.response.status, 200);
    assert.equal(result.body.submitted, false);
    assert.equal(result.body.latest.submitted, false);
  });
});

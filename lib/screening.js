const fs = require("fs");
const path = require("path");

const WATCHMAN_URL = process.env.WATCHMAN_URL || "http://127.0.0.1:8084";
const SCREENING_LINE = 0.8;
const SNAPSHOT_PATH = path.join(__dirname, "..", "data", "measured-run.json");

function pepKeyPresent() {
  return Boolean(process.env.OPENSANCTIONS_API_KEY && process.env.OPENSANCTIONS_API_KEY.trim());
}

async function watchmanJson(path) {
  const response = await fetch(`${WATCHMAN_URL}${path}`);
  if (!response.ok) {
    throw new Error(`Watchman ${path} returned ${response.status}`);
  }
  return response.json();
}

async function watchmanReady() {
  try {
    const info = await watchmanJson("/v2/listinfo");
    const lists = info.lists || {};
    const loaded = ["us_ofac", "eu_csl", "uk_csl", "un_csl"].every((name) => Number(lists[name]) > 0);
    return { ok: loaded, info };
  } catch (error) {
    return { ok: false, error: error.message };
  }
}

async function searchWatchman(party) {
  const params = new URLSearchParams({
    type: party.type,
    name: party.name,
    limit: "1",
  });
  const body = await watchmanJson(`/v2/search?${params.toString()}`);
  const top = (body.entities || [])[0] || null;
  const score = top ? Number(top.match) : 0;
  return {
    partyId: party.id,
    queryName: party.name,
    type: party.type,
    topScore: Number(score.toFixed(3)),
    nearestName: top ? top.name : "No row returned",
    sourceList: top ? top.sourceList : null,
    sourceId: top ? top.sourceID : null,
    hitsAtLine: score >= SCREENING_LINE ? 1 : 0,
  };
}

async function matchPep(party) {
  if (!pepKeyPresent()) {
    return {
      partyId: party.id,
      status: "off",
      reason: "OPENSANCTIONS_API_KEY is not set. PEP stayed off. Credits used: 0.",
      creditsUsed: 0,
    };
  }

  const payload = {
    queries: {
      q: {
        schema: party.type === "person" ? "Person" : "Company",
        properties: { name: [party.name] },
      },
    },
  };

  const response = await fetch("https://api.opensanctions.org/match/peps", {
    method: "POST",
    headers: {
      Authorization: `ApiKey ${process.env.OPENSANCTIONS_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    return {
      partyId: party.id,
      status: "error",
      reason: `OpenSanctions match returned ${response.status}`,
      creditsUsed: 0,
    };
  }

  const body = await response.json();
  const results = (((body.responses || {}).q || {}).results) || [];
  const top = results[0] || null;
  return {
    partyId: party.id,
    status: "screened",
    queryName: party.name,
    topScore: top ? Number(top.score) : 0,
    nearestName: top ? top.caption : "No row returned",
    datasets: top ? top.datasets || [] : [],
    match: Boolean(top && top.match),
    creditsUsed: 1,
  };
}

function partiesFor(demoCase) {
  return [demoCase.subject, ...(demoCase.parties || [])];
}

function recordedScreen(demoCase) {
  if (!fs.existsSync(SNAPSHOT_PATH)) {
    return null;
  }
  const snapshot = JSON.parse(fs.readFileSync(SNAPSHOT_PATH, "utf8"));
  const recorded = snapshot.screening[demoCase.id];
  if (!recorded) {
    return null;
  }
  return {
    ...recorded,
    source: "recorded-run",
    recordedAt: snapshot.measuredAt,
    note: snapshot.note,
  };
}

async function screenCase(demoCase) {
  const ready = await watchmanReady();
  if (!ready.ok) {
    const recorded = recordedScreen(demoCase);
    if (recorded) {
      return recorded;
    }
    throw new Error(ready.error || "Watchman lists are not loaded");
  }

  const queriedAt = new Date().toISOString();
  const sanctions = [];
  const pep = [];
  for (const party of partiesFor(demoCase)) {
    sanctions.push(await searchWatchman(party));
    pep.push(await matchPep(party));
  }

  return {
    caseId: demoCase.id,
    source: "live-watchman",
    queriedAt,
    engine: "Watchman v1.7.1",
    lists: ready.info.lists,
    listHashes: ready.info.listHashes,
    screeningLine: SCREENING_LINE,
    sanctions,
    pep,
    pepMode: pepKeyPresent() ? "opensanctions-api" : "off",
    creditsUsed: pep.reduce((sum, row) => sum + (row.creditsUsed || 0), 0),
  };
}

module.exports = {
  SCREENING_LINE,
  pepKeyPresent,
  watchmanReady,
  screenCase,
  partiesFor,
};

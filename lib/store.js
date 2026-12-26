let runtime = emptyRuntime();

function emptyRuntime() {
  return {
    screening: {},
    decisions: {},
    audit: [],
  };
}

function loadRuntime() {
  return runtime;
}

function saveRuntime(next) {
  runtime = next;
}

function appendAudit(current, event) {
  current.audit.push({
    eventId: `EVT-${String(current.audit.length + 1).padStart(4, "0")}`,
    timestamp: new Date().toISOString(),
    ...event,
  });
}

module.exports = {
  emptyRuntime,
  loadRuntime,
  saveRuntime,
  appendAudit,
};

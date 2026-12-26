const casosEl = document.getElementById("casos");
const detalle = document.getElementById("detalle");
let casoActual = null;
let restante = 90;

function tick() {
  restante = Math.max(0, restante - 1);
  document.getElementById("reloj").textContent = restante + " s";
}
setInterval(tick, 1000);

async function cargar() {
  const estado = await fetch("/api/estado").then((r) => r.json());
  const wm = estado.watchman || {};
  document.getElementById("enlace").textContent = wm.ok
    ? "Watchman local listo"
    : "Watchman cerrado: el caso queda abierto";
  const m = estado.metricas || {};
  const p = (m.paysim && m.paysim.metrics) || {};
  const i = (m.ieeeCis && m.ieeeCis.metrics) || {};
  document.getElementById("metricas").textContent =
    `PaySim ${p.rows || 0} filas, ${p.fraud || 0} fraude / ${p.nonFraud || 0} no fraude. ` +
    `IEEE-CIS ${i.rows || 0} filas, ${i.fraud || 0} fraude / ${i.nonFraud || 0} no fraude. ` +
    "Puntajes de reglas de demo, no un modelo de produccion.";
  casosEl.innerHTML = "";
  (estado.casos || []).forEach((caso) => {
    const btn = document.createElement("button");
    btn.className = "caso";
    btn.innerHTML = `<strong>${caso.id} · ${caso.labelEs}</strong>Puntaje ${caso.fraudScore} · ${caso.subject}`;
    btn.addEventListener("click", () => abrir(caso.id));
    casosEl.appendChild(btn);
  });
  const cola = document.getElementById("cola");
  cola.innerHTML = "";
  (estado.cola || []).forEach((row) => {
    const tr = document.createElement("tr");
    const etiqueta = row.label === "fraud" ? "fraude" : "no fraude";
    const pred = String(row.predictedFraud).toLowerCase() === "true" ? "marcar" : "no marcar";
    const puntaje = Number(row.fraudScore).toFixed(1);
    tr.innerHTML = `<td>${row.source}</td><td>${etiqueta}</td><td>${pred}</td><td>${puntaje}</td><td>${row.indicators}</td>`;
    cola.appendChild(tr);
  });
}

async function abrir(id) {
  const caso = await fetch("/api/caso/" + id).then((r) => r.json());
  casoActual = caso;
  detalle.hidden = false;
  document.getElementById("decision-estado").textContent = "";
  document.getElementById("motivo").value = "";
  document.getElementById("caso-titulo").textContent = caso.id + " · " + caso.labelEs;
  document.getElementById("caso-resumen").textContent = caso.draftEs;
  document.getElementById("puntaje").textContent = "Puntaje de fraude " + caso.fraudScore;
  document.getElementById("indicadores").innerHTML = (caso.indicators || []).map((x) => `<li>${x}</li>`).join("");
  const hechos = []
    .concat((caso.facts || []).map((x) => "Hecho: " + x))
    .concat((caso.statements || []).map((x) => "Dicho: " + x))
    .concat((caso.gaps || []).map((x) => "Hueco: " + x));
  document.getElementById("hechos").innerHTML = hechos.map((x) => `<li>${x}</li>`).join("");
  const s = caso.screening || {};
  const pep = caso.pep || {};
  document.getElementById("cribado").textContent = s.ok
    ? `Watchman ${s.topScore} contra ${s.nearestName || "sin fila"} (${s.nearestList || "n/a"}). PEP: ${pep.status === "blocked" ? "bloqueado" : pep.status}. Congelar: no. Presentar: no.`
    : "Cribado cerrado. El caso sigue abierto. " + (s.error || "");
}

document.getElementById("decision").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!casoActual) return;
  const body = {
    caseId: casoActual.id,
    role: document.getElementById("rol").value,
    action: document.getElementById("accion").value,
    reason: document.getElementById("motivo").value,
  };
  const res = await fetch("/api/decidir", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const payload = await res.json();
  document.getElementById("decision-estado").textContent = res.ok
    ? `Registrado en ${payload.caseId}: ${payload.role} ${payload.action}. Motivo: ${payload.reason}. Presentacion: ninguna.`
    : payload.error;
});

cargar();

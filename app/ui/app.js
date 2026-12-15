const $ = (id) => document.getElementById(id);
const safe = (value, fallback = "—") => value ?? fallback;

async function getJson(path) {
  const response = await fetch(path);
  const body = await response.json();
  if (!response.ok) throw Object.assign(new Error(`${path} returned ${response.status}`), { body, status: response.status });
  return body;
}

async function getReadiness() {
  const response = await fetch("/ready");
  return response.json();
}

function renderChannels(status) {
  const entries = ["openai", "whatsapp", "instagram", "linkedin"];
  $("channels").innerHTML = entries.map((name) => {
    const item = status[name] || { configured: false, missing: [] };
    const label = name === "openai" ? "MODEL GATEWAY" : name.toUpperCase();
    const missing = item.missing?.length ? `missing ${item.missing.length} setting(s)` : "all required settings present";
    return `<div class="channel-row"><div><div class="channel-name">${label}</div><div class="channel-meta">${missing}</div></div><div class="channel-state ${item.configured ? "online" : ""}">${item.configured ? "READY" : "STANDBY"}</div></div>`;
  }).join("");
  $("channel-value").textContent = `${entries.filter((name) => status[name]?.configured).length}/${entries.length}`;
}

async function refresh() {
  try {
    const [health, ready, diagnostics, integrations] = await Promise.all([
      getJson("/health"), getReadiness(), getJson("/diagnostics"), getJson("/integration-status")
    ]);
    $("system-status").textContent = "SYSTEM ONLINE";
    $("health-value").textContent = safe(health.status).toUpperCase();
    $("health-detail").textContent = "process responding";
    $("ready-value").textContent = safe(ready.status).replace("_", " ").toUpperCase();
    $("ready-detail").textContent = ready.missing?.length ? `${ready.missing.length} requirement(s) missing` : "all systems go";
    $("model-value").textContent = safe(diagnostics.model);
    $("model-detail").textContent = `max ${diagnostics.max_agent_steps} agent steps`;
    renderChannels(integrations);
    $("updated-at").textContent = `Last sync ${new Date().toLocaleTimeString()}`;
  } catch (error) {
    $("system-status").textContent = "CORE UNREACHABLE";
    $("health-value").textContent = "OFFLINE";
    $("health-detail").textContent = error.message;
  }
}

$("refresh-button").addEventListener("click", refresh);
$("diagnostics-button").addEventListener("click", () => window.open("/docs", "_blank"));
refresh();

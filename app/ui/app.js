const $ = (id) => document.getElementById(id);
const safe = (value, fallback = "—") => value ?? fallback;
const messages = [];
const offlineTools = ["document_search", "github_project", "task_management"];
const offlineChannels = {
  gemini: { configured: false, missing: ["external API disabled"] },
  whatsapp: { configured: false, missing: ["external delivery disabled"] },
  instagram: { configured: false, missing: ["external delivery disabled"] },
  linkedin: { configured: false, missing: ["external delivery disabled"] },
};
const offlineResponse = (text) => {
  const lower = text.toLowerCase();
  const channel = ["WhatsApp", "Instagram", "LinkedIn"].find((name) => lower.includes(name.toLowerCase()));
  if (channel) return { text: `Offline demo mode recognized your ${channel} request. External delivery is disabled locally.` };
  if (lower.includes("search") || lower.includes("document") || lower.includes("project")) return { text: "Offline demo mode searched the local project knowledge base. A live model can be connected later." };
  return { text: "Offline demo mode is active. I can demonstrate chat, routing, validation, step limits, and status locally." };
};
const escapeHtml = (value) => String(value).replace(/[&<>'"]/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
}[character]));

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
  const entries = ["gemini", "whatsapp", "instagram", "linkedin"];
  $("channels").innerHTML = entries.map((name) => {
    const item = status[name] || { configured: false, missing: [] };
    const label = name === "gemini" ? "GEMINI GATEWAY" : name.toUpperCase();
    const missing = item.missing?.length ? `missing ${item.missing.length} setting(s)` : "all required settings present";
    return `<div class="channel-row"><div><div class="channel-name">${label}</div><div class="channel-meta">${missing}</div></div><div class="channel-state ${item.configured ? "online" : ""}">${item.configured ? "READY" : "STANDBY"}</div></div>`;
  }).join("");
  $("channel-value").textContent = `${entries.filter((name) => status[name]?.configured).length}/${entries.length}`;
}

function renderMessages() {
  const target = $("messages");
  if (!messages.length) return;
  target.innerHTML = messages.map((item) => {
    const tool = item.tool ? `<div class="tool-badge">TOOL · ${escapeHtml(item.tool)}</div>` : "";
    return `<div class="message ${item.role}"><span>${item.role === "user" ? "YOU" : "ASSISTANT"}</span>${tool}<p>${escapeHtml(item.text)}</p></div>`;
  }).join("");
  target.scrollTop = target.scrollHeight;
}

async function sendMessage(text) {
  messages.push({ role: "user", text });
  renderMessages();
  $("chat-state").textContent = "TRANSMITTING";
  try {
    const response = await fetch("/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text }) });
    const body = await response.json();
    if (!response.ok) throw new Error(body.detail || `Chat returned ${response.status}`);
    messages.push({ role: "assistant", text: body.text, tool: body.metadata?.tools_called });
    $("chat-state").textContent = "CONNECTED";
  } catch (error) {
    messages.push({ role: "assistant", ...offlineResponse(text) });
    $("chat-state").textContent = "OFFLINE DEMO";
  }
  renderMessages();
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
    const tools = diagnostics.available_tools || [];
    $("tools-value").textContent = tools.length;
    $("tools-detail").textContent = tools.join(" · ");
    renderChannels(integrations);
    $("updated-at").textContent = `Last sync ${new Date().toLocaleTimeString()}`;
  } catch (error) {
    $("system-status").textContent = "OFFLINE DEMO";
    $("health-value").textContent = "READY";
    $("health-detail").textContent = "local browser fallback active";
    $("ready-value").textContent = "READY";
    $("ready-detail").textContent = "no external services required";
    $("model-value").textContent = "offline-demo";
    $("model-detail").textContent = "deterministic local responses";
    $("tools-value").textContent = offlineTools.length;
    $("tools-detail").textContent = offlineTools.join(" · ");
    renderChannels(offlineChannels);
    $("updated-at").textContent = `Offline demo ${new Date().toLocaleTimeString()}`;
  }
}

$("refresh-button").addEventListener("click", refresh);
$("diagnostics-button").addEventListener("click", () => {
  window.alert("Offline demo mode is active. No backend or external API is required.");
});
$("chat-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = $("chat-input");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  sendMessage(text);
});
refresh();

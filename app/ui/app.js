const $ = (id) => document.getElementById(id);
const safe = (value, fallback = "—") => value ?? fallback;
const messages = [];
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
    messages.push({ role: "assistant", text: `The assistant core is unavailable: ${error.message}` });
    $("chat-state").textContent = "STANDBY";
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
    $("system-status").textContent = "CORE UNREACHABLE";
    $("health-value").textContent = "OFFLINE";
    $("health-detail").textContent = error.message;
  }
}

$("refresh-button").addEventListener("click", refresh);
$("diagnostics-button").addEventListener("click", () => window.open("/docs", "_blank"));
$("chat-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = $("chat-input");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  sendMessage(text);
});
refresh();

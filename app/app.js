let currentSessionId = null;

const sessionsListEl = document.getElementById("sessionsList");
const chatLogEl = document.getElementById("chatLog");
const currentSessionEl = document.getElementById("currentSession");

const newSessionBtn = document.getElementById("newSessionBtn");
const refreshBtn = document.getElementById("refreshBtn");
const loadBtn = document.getElementById("loadBtn");

const chatForm = document.getElementById("chatForm");
const msgInput = document.getElementById("msgInput");

function setCurrentSession(id) {
  currentSessionId = id;
  currentSessionEl.textContent = id ? id : "None";
  renderSessionActive();
}

function renderSessionActive() {
  const items = document.querySelectorAll(".session-item");
  items.forEach((el) => {
    el.classList.toggle("active", el.dataset.sessionId === currentSessionId);
  });
}

function addMessage(role, content, isError = false) {
  const div = document.createElement("div");
  div.className = `msg ${role} ${isError ? "error" : ""}`;
  div.textContent = content;
  chatLogEl.appendChild(div);
  chatLogEl.scrollTop = chatLogEl.scrollHeight;
}

function clearChat() {
  chatLogEl.innerHTML = "";
}

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  const data = await res.json().catch(() => null);

  if (!res.ok) {
    const msg =
      (data && (data.detail || data.message)) ||
      `Request failed (${res.status})`;
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}

async function loadSessions() {
  sessionsListEl.innerHTML = `<div class="muted">Loading...</div>`;
  try {
    const data = await fetchJSON("/sessions");
    const sessions = data.sessions || [];
    sessionsListEl.innerHTML = "";

    if (sessions.length === 0) {
      sessionsListEl.innerHTML = `<div class="muted">No sessions yet.</div>`;
      return;
    }

    sessions.forEach((sid) => {
      const el = document.createElement("div");
      el.className = "session-item";
      el.dataset.sessionId = sid;
      el.textContent = sid;
      el.onclick = async () => {
        setCurrentSession(sid);
        await loadMessages(sid);
      };
      sessionsListEl.appendChild(el);
    });

    renderSessionActive();
  } catch (e) {
    sessionsListEl.innerHTML = `<div class="muted">Failed: ${e.message}</div>`;
  }
}

async function loadMessages(sessionId) {
  if (!sessionId) return;
  clearChat();
  try {
    const data = await fetchJSON(`/messages/${sessionId}`);
    const msgs = data.messages || [];
    msgs.forEach((m) => {
      const role = m.role === "assistant" ? "ai" : "user";
      addMessage(role, m.content);
    });
  } catch (e) {
    addMessage("ai", `Error loading messages: ${e.message}`, true);
  }
}

newSessionBtn.onclick = () => {
  setCurrentSession(crypto.randomUUID());
  clearChat();
  addMessage("ai", "New session created. Send a message to start.");
};

refreshBtn.onclick = loadSessions;

loadBtn.onclick = async () => {
  if (!currentSessionId) {
    addMessage("ai", "Pick a session first or create a new one.", true);
    return;
  }
  await loadMessages(currentSessionId);
};

chatForm.onsubmit = async (ev) => {
  ev.preventDefault();
  const text = msgInput.value.trim();
  if (!text) return;

  if (!currentSessionId) {
    setCurrentSession(crypto.randomUUID());
  }

  addMessage("user", text);
  msgInput.value = "";

  try {
    const payload = { session_id: currentSessionId, message: text };
    const data = await fetchJSON("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (data.reply) addMessage("ai", data.reply);

    await loadSessions();
  } catch (e) {
    addMessage("ai", `Server error: ${e.message}`, true);
  }
};

(async function init() {
  await loadSessions();
})();
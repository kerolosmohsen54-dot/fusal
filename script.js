const STORAGE_KEY = "faisal-chat-session";
let sessionId = localStorage.getItem(STORAGE_KEY);

if (!sessionId) {
  sessionId = crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2);
  localStorage.setItem(STORAGE_KEY, sessionId);
}

const chatPanel = document.getElementById("chatPanel");
const overlay = document.getElementById("overlay");
const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");

function formatTime(date) {
  return new Intl.DateTimeFormat("ar-EG", { hour: "numeric", minute: "2-digit" }).format(new Date(date));
}

function escapeText(text) {
  const element = document.createElement("span");
  element.textContent = text;
  return element.innerHTML;
}

async function loadMessages() {
  try {
    const response = await fetch(`/api/chats/${encodeURIComponent(sessionId)}`);
    if (response.ok) {
      const chat = await response.json();
      return chat.messages || [];
    }
  } catch {}

  try {
    const chats = JSON.parse(localStorage.getItem("faisal-local-chats") || "{}");
    return chats[sessionId]?.messages || [];
  } catch {
    return [];
  }
}

async function saveLocalChat(chat) {
  const chats = JSON.parse(localStorage.getItem("faisal-local-chats") || "{}");
  chats[chat.id] = chat;
  localStorage.setItem("faisal-local-chats", JSON.stringify(chats));
  window.dispatchEvent(new StorageEvent("storage", {
    key: "faisal-local-chats",
    newValue: JSON.stringify(chats),
  }));
  return chat;
}

async function renderMessages() {
  const messages = await loadMessages();

  chatMessages.innerHTML = messages.length
    ? messages.map((message) => `
      <div class="message ${message.sender === "visitor" ? "user" : ""}">
        <p>${escapeText(message.text)}</p>
        <time>${formatTime(message.createdAt)}</time>
      </div>
    `).join("")
    : `<div class="message"><p>مرحبًا بك 👋 كيف نقدر نساعدك في العثور على الوظيفة المناسبة؟</p><time>الآن</time></div>`;

  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function openPanel(panel) {
  overlay.hidden = false;
  panel.classList.add("open");
  panel.setAttribute("aria-hidden", "false");
}

function closePanels() {
  overlay.hidden = true;
  chatPanel.classList.remove("open");
  chatPanel.setAttribute("aria-hidden", "true");
}

document.getElementById("openChat").addEventListener("click", () => openPanel(chatPanel));
document.getElementById("closeChat").addEventListener("click", closePanels);
overlay.addEventListener("click", closePanels);

document.getElementById("newVisitorChat").addEventListener("click", async () => {
  let chat = null;
  try {
    const response = await fetch("/api/chats", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: "محادثة جديدة" }),
    });
    if (response.ok) chat = await response.json();
  } catch {}

  if (!chat) {
    const now = new Date().toISOString();
    chat = {
      id: `chat-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      title: "محادثة جديدة",
      messages: [],
      createdAt: now,
      updatedAt: now,
    };
  }

  sessionId = chat.id;
  localStorage.setItem(STORAGE_KEY, sessionId);
  await saveLocalChat(chat);
  await renderMessages();
});

document.getElementById("newVisitorChat").addEventListener("click", async () => {
  const response = await fetch("/api/chats", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: "محادثة جديدة" }),
  });
  if (!response.ok) return;
  const chat = await response.json();
  sessionId = chat.id;
  localStorage.setItem(STORAGE_KEY, sessionId);
  await renderMessages();
});

document.querySelectorAll(".job-chat").forEach((button) => {
  button.addEventListener("click", async () => {
    const text = `مرحبًا، أنا مهتم بوظيفة: ${button.dataset.job}`;
    await sendMessage(text);
    openPanel(chatPanel);
  });
});

async function sendMessage(text) {
  try {
    const response = await fetch(`/api/chats/${encodeURIComponent(sessionId)}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sender: "visitor", text }),
    });
    if (!response.ok) throw new Error("API unavailable");
  } catch {
    const messages = await loadMessages();
    messages.push({
      id: `visitor-${Date.now()}`,
      sender: "visitor",
      text,
      createdAt: new Date().toISOString(),
    });
    await saveLocalChat({
      id: sessionId,
      title: "محادثة جديدة",
      messages,
      updatedAt: new Date().toISOString(),
    });
  }
  await renderMessages();
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = chatInput.value.trim();
  if (!text) return;
  chatInput.value = "";
  await sendMessage(text);
});

renderMessages();
setInterval(renderMessages, 2500);

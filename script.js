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
  const response = await fetch(`/api/chats/${encodeURIComponent(sessionId)}`);
  if (!response.ok) return [];
  const chat = await response.json();
  return chat.messages || [];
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

document.querySelectorAll(".job-chat").forEach((button) => {
  button.addEventListener("click", async () => {
    const text = `مرحبًا، أنا مهتم بوظيفة: ${button.dataset.job}`;
    await sendMessage(text);
    openPanel(chatPanel);
  });
});

async function sendMessage(text) {
  await fetch(`/api/chats/${encodeURIComponent(sessionId)}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sender: "visitor", text })
  });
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

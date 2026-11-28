let activeChatId = null;

function escapeText(text) {
  const element = document.createElement("span");
  element.textContent = text;
  return element.innerHTML;
}

function formatTime(date) {
  return new Intl.DateTimeFormat("ar-EG", { hour: "numeric", minute: "2-digit" }).format(new Date(date));
}

function getLocalChats() {
  try {
    return JSON.parse(localStorage.getItem("faisal-local-chats") || "{}");
  } catch {
    return {};
  }
}

function saveLocalChats(chats) {
  localStorage.setItem("faisal-local-chats", JSON.stringify(chats));
  window.dispatchEvent(new StorageEvent("storage", {
    key: "faisal-local-chats",
    newValue: JSON.stringify(chats),
  }));
}

async function loadChats() {
  let chats = [];

  try {
    const response = await fetch("/api/chats");
    if (response.ok) {
      const data = await response.json();
      chats = data.chats || [];
    }
  } catch {}

  const localChats = Object.values(getLocalChats());
  const merged = new Map();
  chats.forEach((chat) => merged.set(chat.id, chat));
  localChats.forEach((chat) => {
    const apiChat = merged.get(chat.id);
    if (!apiChat || String(chat.updatedAt || "").localeCompare(String(apiChat.updatedAt || "")) >= 0) {
      merged.set(chat.id, chat);
    }
  });
  chats = [...merged.values()].sort((a, b) =>
    String(b.updatedAt || "").localeCompare(String(a.updatedAt || "")),
  );

  const list = document.getElementById("chatList");
  list.innerHTML = chats.map((chat) => {
    const last = chat.messages[chat.messages.length - 1];
    return `
      <button class="chat-item ${chat.id === activeChatId ? "active" : ""}" type="button" data-chat-id="${chat.id}">
        <span class="chat-item-avatar">ز</span>
        <span class="chat-item-copy">
          <strong>${escapeText(chat.title)}</strong>
          <span>${escapeText(last ? last.text : "لا توجد رسائل بعد")}</span>
        </span>
      </button>
    `;
  }).join("");

  list.querySelectorAll(".chat-item").forEach((button) => {
    button.addEventListener("click", () => openChat(button.dataset.chatId));
  });
}

async function openChat(chatId) {
  activeChatId = chatId;
  let chat = null;

  try {
    const response = await fetch(`/api/chats/${encodeURIComponent(chatId)}`);
    if (response.ok) chat = await response.json();
  } catch {}

  if (!chat) chat = getLocalChats()[chatId];
  if (!chat) chat = { id: chatId, title: "محادثة جديدة", messages: [] };

  document.getElementById("chatTitle").textContent = chat.title;
  const conversation = document.getElementById("conversation");
  conversation.innerHTML = chat.messages.length
    ? chat.messages.map((message) => `
      <div class="message ${message.sender === "admin" ? "admin" : ""}">
        <p>${escapeText(message.text)}</p>
        <time>${formatTime(message.createdAt)}</time>
      </div>
    `).join("")
    : `<div class="empty-state"><div>F</div><h1>${escapeText(chat.title)}</h1><p>ابدأ الرد على هذه المحادثة.</p></div>`;
  conversation.scrollTop = conversation.scrollHeight;
  await loadChats();
}

document.getElementById("newChat").addEventListener("click", async () => {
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
    chat = { id: `chat-${Date.now()}`, title: "محادثة جديدة", messages: [], createdAt: now, updatedAt: now };
  }

  const chats = getLocalChats();
  chats[chat.id] = chat;
  saveLocalChats(chats);
  await loadChats();
  await openChat(chat.id);
});

document.getElementById("replyForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!activeChatId) return;

  const input = document.getElementById("replyInput");
  const text = input.value.trim();
  if (!text) return;

  let savedByApi = false;
  try {
    const response = await fetch(`/api/chats/${encodeURIComponent(activeChatId)}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sender: "admin", text }),
    });
    savedByApi = response.ok;
  } catch {}

  const chats = getLocalChats();
  const chat = chats[activeChatId] || {
    id: activeChatId,
    title: "محادثة جديدة",
    messages: [],
  };
  chat.messages.push({
    id: `admin-${Date.now()}`,
    sender: "admin",
    text,
    createdAt: new Date().toISOString(),
  });
  chat.updatedAt = new Date().toISOString();
  chats[activeChatId] = chat;
  saveLocalChats(chats);

  input.value = "";
  await openChat(activeChatId);
  void savedByApi;
});

window.addEventListener("storage", (event) => {
  if (event.key === "faisal-local-chats") {
    loadChats();
    if (activeChatId) openChat(activeChatId);
  }
});

loadChats();
setInterval(async () => {
  await loadChats();
  if (activeChatId) await openChat(activeChatId);
}, 2500);

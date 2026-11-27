let activeChatId = null;

function escapeText(text) {
  const element = document.createElement("span");
  element.textContent = text;
  return element.innerHTML;
}

function formatTime(date) {
  return new Intl.DateTimeFormat("ar-EG", { hour: "numeric", minute: "2-digit" }).format(new Date(date));
}

async function loadChats() {
  const response = await fetch("/api/chats");
  const data = await response.json();
  const chats = data.chats || [];
  const list = document.getElementById("chatList");

  list.innerHTML = chats.map((chat) => {
    const last = chat.messages[chat.messages.length - 1];
    const preview = last ? last.text : "لا توجد رسائل بعد";
    return `
      <button class="chat-item ${chat.id === activeChatId ? "active" : ""}" type="button" data-chat-id="${chat.id}">
        <span class="chat-item-avatar">ز</span>
        <span class="chat-item-copy"><strong>${escapeText(chat.title)}</strong><span>${escapeText(preview)}</span></span>
      </button>
    `;
  }).join("");

  list.querySelectorAll(".chat-item").forEach((button) => {
    button.addEventListener("click", () => openChat(button.dataset.chatId));
  });
}

async function openChat(chatId) {
  activeChatId = chatId;
  const response = await fetch(`/api/chats/${encodeURIComponent(chatId)}`);
  const chat = await response.json();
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
  const response = await fetch("/api/chats", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: "محادثة جديدة" })
  });
  const chat = await response.json();
  await loadChats();
  await openChat(chat.id);
});

document.getElementById("replyForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!activeChatId) return;

  const input = document.getElementById("replyInput");
  const text = input.value.trim();
  if (!text) return;

  await fetch(`/api/chats/${encodeURIComponent(activeChatId)}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sender: "admin", text })
  });
  input.value = "";
  await openChat(activeChatId);
});

loadChats();
setInterval(async () => {
  await loadChats();
  if (activeChatId) await openChat(activeChatId);
}, 2500);

const memory = new Map();

function env(name) { return process.env[name] || ""; }
function config() {
  const url = env("KV_REST_API_URL") || env("UPSTASH_REDIS_REST_URL");
  const token = env("KV_REST_API_TOKEN") || env("UPSTASH_REDIS_REST_TOKEN");
  return url && token ? { url: url.replace(/\/$/, ""), token } : null;
}

async function kv(method, path) {
  const c = config();
  if (!c) return null;
  const response = await fetch(`${c.url}/${method}/${path}`, {
    headers: { Authorization: `Bearer ${c.token}` },
  });
  if (!response.ok) throw new Error(`Redis ${response.status}`);
  return (await response.json()).result ?? null;
}

export async function getIndex() {
  const c = config();
  if (c) {
    const value = await kv("get", "faisal-chat-index");
    if (value) { try { return JSON.parse(value); } catch {} }
  }
  return [...memory.keys()];
}

export async function getChat(id) {
  const c = config();
  if (c) {
    const value = await kv("get", `faisal-chat-${id}`);
    if (value) { try { return JSON.parse(value); } catch {} }
  }
  return memory.get(id) || null;
}

export async function saveChat(chat) {
  const c = config();
  if (c) {
    let index = await getIndex();
    if (!index.includes(chat.id)) index = [chat.id, ...index];
    await kv("set", `faisal-chat-${encodeURIComponent(chat.id)}/${encodeURIComponent(JSON.stringify(chat))}`);
    await kv("set", `faisal-chat-index/${encodeURIComponent(JSON.stringify(index))}`);
  } else {
    memory.set(chat.id, chat);
  }
  return chat;
}

export async function listChats() {
  const chats = [];
  for (const id of await getIndex()) {
    const chat = await getChat(id);
    if (chat) chats.push(chat);
  }
  return chats.sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
}

export async function createChat(title = "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", chatId) {
  const id = chatId || `chat-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  const now = new Date().toISOString();
  return saveChat({ id, title, messages: [], createdAt: now, updatedAt: now });
}

export async function appendMessage(chatId, sender, text) {
  const chat = (await getChat(chatId)) || await createChat("Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", chatId);
  const message = { id: `${chat.messages.length + 1}-${Date.now()}`, sender: sender === "admin" ? "admin" : "visitor", text, createdAt: new Date().toISOString() };
  chat.messages.push(message);
  chat.updatedAt = message.createdAt;
  await saveChat(chat);
  return message;
}

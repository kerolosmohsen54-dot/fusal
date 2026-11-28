import json
import os
import threading
import urllib.request
from datetime import datetime, timezone

memory = {}
lock = threading.Lock()


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def get_kv_config():
    url = os.environ.get("KV_REST_API_URL") or os.environ.get("UPSTASH_REDIS_REST_URL")
    token = os.environ.get("KV_REST_API_TOKEN") or os.environ.get("UPSTASH_REDIS_REST_TOKEN")
    return (url, token) if url and token else (None, None)


def kv_request(command):
    url, token = get_kv_config()
    if not url or not token:
        return None
    request = urllib.request.Request(
        f"{url.rstrip('/')}/{command}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("result")
    except Exception:
        return None


def get_index():
    result = kv_request("get/faisal-chat-index")
    if result:
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return []
    with lock:
        return list(memory.keys())


def get_chat(chat_id):
    result = kv_request(f"get/faisal-chat-{chat_id}")
    if result:
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return None
    with lock:
        return memory.get(chat_id)


def save_chat(chat):
    url, token = get_kv_config()
    chat_id = chat["id"]
    if url and token:
        index = get_index()
        if chat_id not in index:
            index.insert(0, chat_id)
        import urllib.parse
        chat_payload = urllib.parse.quote(json.dumps(chat, ensure_ascii=False, separators=(",", ":")), safe="")
        index_payload = urllib.parse.quote(json.dumps(index, ensure_ascii=False, separators=(",", ":")), safe="")
        kv_request(f"set/faisal-chat-{urllib.parse.quote(chat_id, safe='')}/{chat_payload}")
        kv_request(f"set/faisal-chat-index/{index_payload}")
        return
    with lock:
        memory[chat_id] = chat


def list_chats():
    result = []
    for chat_id in get_index():
        chat = get_chat(chat_id)
        if chat:
            result.append(chat)
    return sorted(result, key=lambda chat: chat.get("updatedAt", ""), reverse=True)


def create_chat(title="Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", chat_id=None):
    if not chat_id:
        chat_id = f"chat-{int(datetime.now().timestamp() * 1000)}"
    chat = {
        "id": chat_id,
        "title": title,
        "messages": [],
        "createdAt": now_iso(),
        "updatedAt": now_iso(),
    }
    save_chat(chat)
    return chat


def append_message(chat_id, sender, text):
    chat = get_chat(chat_id) or create_chat(chat_id=chat_id)
    message = {
        "id": f"{len(chat['messages']) + 1}-{datetime.now().timestamp()}",
        "sender": sender if sender in ("visitor", "admin") else "visitor",
        "text": text,
        "createdAt": now_iso(),
    }
    chat["messages"].append(message)
    chat["updatedAt"] = now_iso()
    save_chat(chat)
    return message
import json
import os
import threading
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

memory = {}
lock = threading.Lock()
ROOT = Path(__file__).resolve().parent.parent
LOCAL_FILE = ROOT / "chat-data.json"


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def get_kv_config():
    url = os.environ.get("KV_REST_API_URL") or os.environ.get("UPSTASH_REDIS_REST_URL")
    token = os.environ.get("KV_REST_API_TOKEN") or os.environ.get("UPSTASH_REDIS_REST_TOKEN")
    return (url, token) if url and token else (None, None)


def kv_request(command):
    url, token = get_kv_config()
    if not url or not token:
        return None

    request = urllib.request.Request(
        f"{url.rstrip('/')}/{command}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="GET"
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8")).get("result")


def get_index():
    result = kv_request("get/faisal-chat-index")
    if result:
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return []

    with lock:
        if memory:
            return list(memory.keys())
        if LOCAL_FILE.exists():
            try:
                data = json.loads(LOCAL_FILE.read_text(encoding="utf-8"))
                return list(data.get("chats", {}).keys())
            except json.JSONDecodeError:
                return []
    return []


def get_chat(chat_id):
    result = kv_request(f"get/faisal-chat-{chat_id}")
    if result:
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return None

    with lock:
        if chat_id in memory:
            return memory[chat_id]
        if LOCAL_FILE.exists():
            try:
                data = json.loads(LOCAL_FILE.read_text(encoding="utf-8"))
                return data.get("chats", {}).get(chat_id)
            except json.JSONDecodeError:
                return None
    return None


def save_chat(chat):
    url, token = get_kv_config()
    chat_id = chat["id"]

    if url and token:
        index = get_index()
        if chat_id not in index:
            index.insert(0, chat_id)

        chat_payload = json.dumps(chat, ensure_ascii=False, separators=(",", ":"))
        index_payload = json.dumps(index, ensure_ascii=False, separators=(",", ":"))

        def encode(value):
            import urllib.parse
            return urllib.parse.quote(value, safe="")

        for command in (
            f"set/faisal-chat-{encode(chat_id)}/{encode(chat_payload)}",
            f"set/faisal-chat-index/{encode(index_payload)}",
        ):
            kv_request(command)
        return

    with lock:
        memory[chat_id] = chat
        data = {"chats": memory, "newChatCounter": 1}
        LOCAL_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def list_chats():
    result = []
    for chat_id in get_index():
        chat = get_chat(chat_id)
        if chat:
            result.append(chat)
    return sorted(result, key=lambda chat: chat.get("updatedAt", ""), reverse=True)


def create_chat(title="Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", chat_id=None):
    if not chat_id:
        chat_id = f"chat-{int(datetime.now().timestamp() * 1000)}"
    chat = {
        "id": chat_id,
        "title": title,
        "messages": [],
        "createdAt": now_iso(),
        "updatedAt": now_iso(),
    }
    save_chat(chat)
    return chat


def append_message(chat_id, sender, text):
    chat = get_chat(chat_id) or create_chat(chat_id=chat_id)
    message = {
        "id": f"{len(chat['messages']) + 1}-{datetime.now().timestamp()}",
        "sender": sender if sender in ("visitor", "admin") else "visitor",
        "text": text,
        "createdAt": now_iso(),
    }
    chat["messages"].append(message)
    chat["updatedAt"] = now_iso()
    save_chat(chat)
    return message

import json
import mimetypes
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "chat-data.json"
lock = threading.Lock()


def load_data():
    if not DATA_FILE.exists():
        return {"chats": {}, "newChatCounter": 1}
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"chats": {}, "newChatCounter": 1}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def now_iso():
    return datetime.now(timezone.utc).isoformat()


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/chats":
            with lock:
                chats = load_data()["chats"]
            ordered = sorted(chats.values(), key=lambda chat: chat.get("updatedAt", ""), reverse=True)
            self.send_json(200, {"chats": ordered})
            return

        if path.startswith("/api/chats/"):
            chat_id = path.rsplit("/", 1)[-1]
            with lock:
                chat = load_data()["chats"].get(chat_id)
            self.send_json(200, chat or {"id": chat_id, "messages": [], "title": "محادثة جديدة"})
            return

        if path == "/":
            path = "/index.html"

        file_path = (ROOT / path.lstrip("/")).resolve()
        if ROOT not in file_path.parents and file_path != ROOT:
            self.send_error(403)
            return
        if not file_path.is_file():
            self.send_error(404)
            return

        content = file_path.read_bytes()
        mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == "/api/chats":
            payload = self.read_json()
            with lock:
                data = load_data()
                counter = data["newChatCounter"]
                chat_id = payload.get("id") or f"chat-{counter}"
                data["newChatCounter"] = counter + 1
                data["chats"][chat_id] = {
                    "id": chat_id,
                    "title": payload.get("title", f"محادثة جديدة #{counter}"),
                    "messages": [],
                    "createdAt": now_iso(),
                    "updatedAt": now_iso()
                }
                save_data(data)
            self.send_json(201, data["chats"][chat_id])
            return

        if path.startswith("/api/chats/") and path.endswith("/messages"):
            parts = path.strip("/").split("/")
            chat_id = parts[2]
            payload = self.read_json()
            text = str(payload.get("text", "")).strip()
            sender = str(payload.get("sender", "visitor"))
            if not text:
                self.send_json(400, {"error": "Message text is required"})
                return
            with lock:
                data = load_data()
                chat = data["chats"].setdefault(chat_id, {
                    "id": chat_id,
                    "title": "محادثة جديدة",
                    "messages": [],
                    "createdAt": now_iso(),
                    "updatedAt": now_iso()
                })
                message = {
                    "id": f"{len(chat['messages']) + 1}-{datetime.now().timestamp()}",
                    "sender": sender if sender in ("visitor", "admin") else "visitor",
                    "text": text,
                    "createdAt": now_iso()
                }
                chat["messages"].append(message)
                chat["updatedAt"] = now_iso()
                save_data(data)
            self.send_json(201, message)
            return

        self.send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 4173), Handler)
    print("Faisal server running at http://127.0.0.1:4173")
    server.serve_forever()

import json
import sys

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import append_message


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")
    if method == "OPTIONS":
        start_response("204 No Content", [
            ("Access-Control-Allow-Origin", "*"),
            ("Access-Control-Allow-Methods", "POST, OPTIONS"),
            ("Access-Control-Allow-Headers", "Content-Type"),
        ])
        return [b""]

    if method != "POST":
        body = json.dumps({"error": "Method not allowed"}).encode("utf-8")
        start_response("405 Method Not Allowed", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Access-Control-Allow-Origin", "*"),
            ("Content-Length", str(len(body))),
        ])
        return [body]

    length = int(environ.get("CONTENT_LENGTH") or 0)
    body = environ["wsgi.input"].read(length) if length else b""
    payload = json.loads(body.decode("utf-8")) if body else {}
    text = str(payload.get("text", "")).strip()
    if not text:
        body = json.dumps({"error": "Message text is required"}).encode("utf-8")
        start_response("400 Bad Request", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Access-Control-Allow-Origin", "*"),
            ("Content-Length", str(len(body))),
        ])
        return [body]

    parts = environ.get("PATH_INFO", "").strip("/").split("/")
    chat_id = parts[-2] if len(parts) >= 2 else ""
    message = append_message(chat_id, payload.get("sender", "visitor"), text)
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    start_response("201 Created", [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Access-Control-Allow-Origin", "*"),
        ("Content-Length", str(len(body))),
    ])
    return [body]
import json
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import append_message


class handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        text = str(payload.get("text", "")).strip()
        if not text:
            self.send_json(400, {"error": "Message text is required"})
            return
        parts = self.path.strip("/").split("/")
        chat_id = parts[2]
        message = append_message(chat_id, payload.get("sender", "visitor"), text)
        self.send_json(201, message)

    def log_message(self, format, *args):
        return

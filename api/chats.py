import json
import sys
from urllib.parse import urlparse

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import create_chat, list_chats


def send_json(start_response, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    reason = "Created" if status == 201 else "OK"
    start_response(f"{status} {reason}", [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Access-Control-Allow-Origin", "*"),
        ("Content-Length", str(len(body))),
    ])
    return [body]


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")

    if method == "OPTIONS":
        start_response("204 No Content", [
            ("Access-Control-Allow-Origin", "*"),
            ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
            ("Access-Control-Allow-Headers", "Content-Type"),
        ])
        return [b""]

    if method == "GET":
        return send_json(start_response, 200, {"chats": list_chats()})

    if method == "POST":
        length = int(environ.get("CONTENT_LENGTH") or 0)
        body = environ["wsgi.input"].read(length) if length else b""
        payload = json.loads(body.decode("utf-8")) if body else {}
        chat = create_chat(payload.get("title", "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©"), payload.get("id"))
        return send_json(start_response, 201, chat)

    return send_json(start_response, 405, {"error": "Method not allowed"})
import json
import sys
from urllib.parse import urlparse

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import create_chat, list_chats


def send_json(start_response, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(f"{status} OK", [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Access-Control-Allow-Origin", "*"),
        ("Content-Length", str(len(body))),
    ])
    return [body]


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD", "GET")

    if method == "OPTIONS":
        start_response("204 No Content", [
            ("Access-Control-Allow-Origin", "*"),
            ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
            ("Access-Control-Allow-Headers", "Content-Type"),
        ])
        return [b""]

    if method == "GET":
        return send_json(start_response, 200, {"chats": list_chats()})

    if method == "POST":
        length = int(environ.get("CONTENT_LENGTH") or 0)
        body = environ["wsgi.input"].read(length) if length else b""
        payload = json.loads(body.decode("utf-8")) if body else {}
        chat = create_chat(payload.get("title", "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©"), payload.get("id"))
        return send_json(start_response, 201, chat)

    return send_json(start_response, 405, {"error": "Method not allowed"})
import json
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import create_chat, list_chats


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
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        self.send_json(200, {"chats": list_chats()})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        chat = create_chat(payload.get("title", "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©"), payload.get("id"))
        self.send_json(201, chat)

    def log_message(self, format, *args):
        return

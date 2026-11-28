import json
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import get_chat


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
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.end_headers()

    def do_GET(self):
        chat_id = self.path.rstrip("/").split("/")[-1]
        chat = get_chat(chat_id)
        self.send_json(200, chat or {"id": chat_id, "title": "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", "messages": []})

    def log_message(self, format, *args):
        return

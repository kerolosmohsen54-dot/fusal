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
        return send_json(start_response, 200, chat)

    return send_json(start_response, 405, {"error": "Method not allowed"})

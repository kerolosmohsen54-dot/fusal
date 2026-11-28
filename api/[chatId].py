import json
import sys

sys.path.insert(0, __file__.rsplit("/api/", 1)[0] + "/api")
from chat_store import get_chat


def app(environ, start_response):
    if environ.get("REQUEST_METHOD") == "OPTIONS":
        start_response("204 No Content", [
            ("Access-Control-Allow-Origin", "*"),
            ("Access-Control-Allow-Methods", "GET, OPTIONS"),
        ])
        return [b""]

    parts = environ.get("PATH_INFO", "").strip("/").split("/")
    chat_id = parts[-1] if parts else ""
    chat = get_chat(chat_id)
    payload = chat or {"id": chat_id, "title": "Ù…Ø­Ø§Ø¯Ø«Ø© Ø¬Ø¯ÙŠØ¯Ø©", "messages": []}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response("200 OK", [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Access-Control-Allow-Origin", "*"),
        ("Content-Length", str(len(body))),
    ])
    return [body]

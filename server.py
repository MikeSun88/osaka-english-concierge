#!/usr/bin/env python3
"""Osaka English Concierge -- local demo server (Python stdlib only).

Run:  python3 server.py            -> http://localhost:8000
Env:  INFERENCE_PROVIDER=mock|chutes|auto   (default mock)
      CHUTES_API_KEY=cpk_...                 (only for chutes/auto)
      CHUTES_MODEL=Qwen/Qwen3.5-27B-TEE      (optional override)
      PORT=8000

Endpoints:
  GET  /              web UI
  GET  /api/health    {"provider": ..., "model": ...}
  POST /api/caption   {"japanese": "..."}            -> English post
  POST /api/menu      {"question": "...", "menu": "..."} -> English answer
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app.inference import get_provider
from app.samples import CAPTION_SAMPLES, MENU_SAMPLES

ROOT = Path(__file__).parent
PROVIDER = get_provider()


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (ROOT / "static" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/samples":
            self._json(200, {"captions": CAPTION_SAMPLES, "menus": MENU_SAMPLES})
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "provider": PROVIDER.name,
                             "model": PROVIDER.model})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self._json(400, {"error": "bad Content-Length"})
        if length > 64_000:
            return self._json(413, {"error": "input too large — please shorten it"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("object expected")
        except (ValueError, json.JSONDecodeError):
            return self._json(400, {"error": "invalid JSON — please retry"})
        try:
            if self.path == "/api/caption":
                jp = data.get("japanese")
                jp = jp.strip() if isinstance(jp, str) else ""
                if not jp:
                    return self._json(400, {"error":
                        "Please paste a Japanese caption first — or tap a sample above."})
                r = PROVIDER.caption(jp[:2000])
            elif self.path == "/api/menu":
                q = data.get("question")
                menu = data.get("menu")
                q = q.strip() if isinstance(q, str) else ""
                menu = menu.strip() if isinstance(menu, str) else ""
                if not menu:
                    return self._json(400, {"error":
                        "Please paste the menu text first — or tap a sample above."})
                if not q:
                    return self._json(400, {"error":
                        "Please type your question in English, e.g. 'What should I order?'"})
                r = PROVIDER.menu_answer(q[:500], menu[:4000])
            else:
                return self._json(404, {"error": "page not found"})
        except Exception as e:  # surface provider errors honestly in the UI
            return self._json(502, {"error": str(e)})
        self._json(200, {"text": r.text, "provider": r.provider,
                         "model": r.model, "usage": r.usage})

    def log_message(self, fmt, *args):  # quieter logs
        print(f"{self.command} {self.path}")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Osaka English Concierge -> http://localhost:{port}")
    print(f"Inference provider: {PROVIDER.name} ({PROVIDER.model})")
    if PROVIDER.name == "mock":
        print("MOCK MODE: no subnet call is being made. "
              "Set INFERENCE_PROVIDER=chutes + CHUTES_API_KEY for live SN64.")
    host = os.environ.get("HOST", "127.0.0.1")
    ThreadingHTTPServer((host, port), Handler).serve_forever()

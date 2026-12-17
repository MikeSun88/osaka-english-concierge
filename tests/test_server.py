"""Offline server tests: mock provider only, localhost, no network beyond it."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.pop("INFERENCE_PROVIDER", None)
os.environ.pop("CHUTES_API_KEY", None)

import server  # noqa: E402
from app.samples import CAPTION_SAMPLES, MENU_SAMPLES  # noqa: E402


class TestServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
            return r.status, json.loads(r.read().decode())

    def _post(self, path, payload):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode())

    def test_health_is_mock(self):
        code, d = self._get("/api/health")
        self.assertEqual(code, 200)
        self.assertEqual(d["provider"], "mock")

    def test_samples_endpoint(self):
        code, d = self._get("/api/samples")
        self.assertEqual(code, 200)
        self.assertGreaterEqual(len(d["captions"]), 3)
        self.assertGreaterEqual(len(d["menus"]), 3)

    def test_every_caption_sample_works_in_mock(self):
        for s in CAPTION_SAMPLES:
            code, d = self._post("/api/caption", {"japanese": s["japanese"]})
            self.assertEqual(code, 200, s["id"])
            self.assertEqual(d["provider"], "mock")
            self.assertIn("#osakafood", d["text"])

    def test_every_menu_sample_works_in_mock(self):
        for s in MENU_SAMPLES:
            code, d = self._post("/api/menu",
                                 {"question": s["question"], "menu": s["menu"]})
            self.assertEqual(code, 200, s["id"])
            self.assertEqual(d["provider"], "mock")
            self.assertTrue(d["text"])

    def test_spicy_menu_is_detected(self):
        code, d = self._post("/api/menu", {
            "question": "Is anything spicy?",
            "menu": "辛味噌ラーメン ¥1,050"})
        self.assertEqual(code, 200)
        self.assertIn("spicy", d["text"].lower())

    def test_empty_caption_friendly_error(self):
        code, d = self._post("/api/caption", {"japanese": "  "})
        self.assertEqual(code, 400)
        self.assertIn("sample", d["error"])

    def test_missing_menu_and_question_errors(self):
        code, d = self._post("/api/menu", {"question": "hi", "menu": ""})
        self.assertEqual(code, 400)
        self.assertIn("menu", d["error"].lower())
        code, d = self._post("/api/menu", {"question": "", "menu": "たこ焼き"})
        self.assertEqual(code, 400)
        self.assertIn("question", d["error"].lower())

    def test_non_string_input_rejected(self):
        code, _ = self._post("/api/caption", {"japanese": 123})
        self.assertEqual(code, 400)

    def test_unknown_path_404(self):
        code, _ = self._post("/api/nope", {})
        self.assertEqual(code, 404)


if __name__ == "__main__":
    unittest.main()

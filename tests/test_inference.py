"""Offline tests for the mock provider + provider selection. No network."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.inference import MockProvider, get_provider  # noqa: E402


class TestMock(unittest.TestCase):
    def setUp(self):
        self.p = MockProvider()

    def test_caption_is_labelled_mock(self):
        r = self.p.caption("本日限定！焼きたてたこ焼き 8個 ¥600")
        self.assertEqual(r.provider, "mock")
        self.assertIn("takoyaki", r.text)
        self.assertIn("¥600", r.text)
        self.assertIn("#osakafood", r.text)

    def test_menu_answer(self):
        r = self.p.menu_answer("Is anything spicy?",
                               "たこ焼き ¥600 / お好み焼き ¥900")
        self.assertEqual(r.provider, "mock")
        self.assertIn("takoyaki", r.text)
        self.assertIn("spicy", r.text.lower())

    def test_default_provider_is_mock(self):
        os.environ.pop("INFERENCE_PROVIDER", None)
        os.environ.pop("CHUTES_API_KEY", None)
        self.assertEqual(get_provider().name, "mock")

    def test_chutes_without_key_fails_loudly(self):
        os.environ["INFERENCE_PROVIDER"] = "chutes"
        os.environ.pop("CHUTES_API_KEY", None)
        try:
            with self.assertRaises(RuntimeError):
                get_provider()
        finally:
            os.environ.pop("INFERENCE_PROVIDER", None)


if __name__ == "__main__":
    unittest.main()

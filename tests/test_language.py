"""Run with python -m unittest discover -s tests. No models or native library required."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from wyoming.asr import Transcribe

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tinyasr" / "src"))
with patch("ctypes.CDLL"):
    from server import Handler, default_language


class LanguageTests(unittest.IsolatedAsyncioTestCase):
    def test_only_one_preload(self):
        self.assertEqual(default_language(["cs"]), "cs")
        self.assertEqual(default_language(["en"]), "en")

    def test_legacy_fallback(self):
        for tags in ([], ["unknown"], ["cs", "en"]):
            self.assertEqual(default_language(tags), "ar")

    async def test_missing_language(self):
        model = Mock()
        handler = Handler(model, None, None, fallback=default_language(["cs"]))
        self.assertEqual(handler.lang, "cs")
        await handler.handle_event(Transcribe().event())
        self.assertEqual(handler.lang, "cs")
        await handler.handle_event(Transcribe(language="").event())
        self.assertEqual(handler.lang, "cs")

    async def test_explicit_language(self):
        handler = Handler(Mock(), None, None, fallback="cs")
        await handler.handle_event(Transcribe(language="en-US").event())
        self.assertEqual(handler.lang, "en-US")
        await handler.handle_event(Transcribe(language="unknown").event())
        self.assertEqual((await handler.recognize()).data["code"], "unsupported-language")

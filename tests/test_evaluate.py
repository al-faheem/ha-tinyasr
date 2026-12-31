"""Local evaluation checks with synthetic bytes and no network."""
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import evaluate


class EvaluationTests(unittest.TestCase):
    def test_scoring(self):
        ref = evaluate.words("OTEVŘI,   lamely!")
        self.assertEqual(ref, evaluate.words("otevr\u030ci lamely"))
        self.assertEqual(evaluate.edits(ref, []), 2)
        self.assertEqual(evaluate.edits(ref, ["zavři", "jen", "lamely"]), 2)

    def test_empty_and_warmup(self):
        recognize = Mock(side_effect=["ignored", "Hello!", ""])
        with patch("evaluate.time.perf_counter", side_effect=[0, 0.125, 1, 1.375]):
            result = evaluate.evaluate([(["hello"], bytes(32000)), (["a", "b"], bytes(32000))], recognize)
        self.assertEqual(result, "exact 1/2, empty 1, WER 2/3 (66.7%), median 250 ms, p90 375 ms, RTF 0.250")

    def test_wav_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "set.csv"
            manifest.write_text('file,text\none.wav,"Hello, world"\n', encoding="utf-8")
            for rate in (16000, 8000):
                with wave.open(str(manifest.with_name("one.wav")), "wb") as wav:
                    wav.setparams((1, 2, rate, 0, "NONE", ""))
                    wav.writeframes(bytes(320))
                if rate == 16000:
                    self.assertEqual(list(evaluate.clips(manifest)), [(["hello", "world"], bytes(320))])
                else:
                    with self.assertRaises(ValueError):
                        list(evaluate.clips(manifest))

    @patch("evaluate.http.client.HTTPSConnection")
    def test_stt_only(self, client):
        conn = client.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"result":"success","text":"Hello"}'
        args = evaluate.urlsplit("https://ha.example.org"), "stt.tinyasr", "en", "test", bytes(320)
        self.assertEqual(evaluate.transcribe(*args), "Hello")
        method, path, body, headers = conn.request.call_args.args
        self.assertEqual((method, path, body), ("POST", "/api/stt/stt.tinyasr", bytes(320)))
        self.assertIn("language=en", headers["X-Speech-Content"])
        response.status = 302
        with self.assertRaises(RuntimeError):
            evaluate.transcribe(*args)
        self.assertEqual(conn.request.call_count, 2)

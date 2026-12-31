"""Evaluate short WAV clips through Home Assistant STT. See EVALUATION.md."""
import argparse
import csv
import getpass
import http.client
import json
import math
import statistics
import time
import unicodedata
import wave
from pathlib import Path
from urllib.parse import urlsplit


def words(text):
    text = unicodedata.normalize("NFC", text.casefold())
    return "".join(" " if unicodedata.category(c).startswith("P") else c for c in text).split()


def edits(reference, hypothesis):
    row = list(range(len(hypothesis) + 1))
    for word in reference:
        new = [row[0] + 1]
        for j, other in enumerate(hypothesis):
            new.append(min(row[j + 1] + 1, new[-1] + 1, row[j] + (word != other)))
        row = new
    return row[-1]


def clips(manifest):
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 1):
            ref = words(row["text"])
            with wave.open(str(manifest.parent / row["file"]), "rb") as wav:
                if wav.getparams()[:3] != (1, 2, 16000) or wav.getcomptype() != "NONE":
                    raise ValueError(f"Clip {i}: expected 16 kHz mono 16-bit PCM")
                pcm = wav.readframes(16000 * 30 + 1)
                if not ref or not 0 < len(pcm) <= 32000 * 30 or len(pcm) != 2 * wav.getnframes():
                    raise ValueError(f"Clip {i}: check reference and duration (up to 30 s)")
            yield ref, pcm


def transcribe(url, entity, language, token, pcm):
    client = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    conn = client(url.hostname, url.port, timeout=60)
    headers = {
        "Authorization": "Bearer " + token,
        "Content-Type": "audio/wav",
        "X-Speech-Content": "format=wav; codec=pcm; sample_rate=16000; bit_rate=16; "
                            "channel=1; language=" + language,
    }
    try:
        # Home Assistant's STT endpoint expects the samples without the WAV header.
        conn.request("POST", "/api/stt/" + entity, pcm, headers)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"STT HTTP {response.status}")
        data = json.load(response)
        if data.get("result") != "success":
            raise RuntimeError("STT request failed")
        return data.get("text") or ""
    finally:
        conn.close()


def evaluate(samples, recognize):
    times = []
    errors = total = exact = empty = byte_count = 0
    for i, (ref, pcm) in enumerate(samples, 1):
        if i == 1:
            recognize(pcm)  # discard warm-up
        start = time.perf_counter()
        result = recognize(pcm)
        times.append(time.perf_counter() - start)
        hyp = words(result)
        empty += not hyp
        exact += ref == hyp
        errors += edits(ref, hyp)
        total += len(ref)
        byte_count += len(pcm)
    if not times:
        raise ValueError("No clips")
    p90 = sorted(times)[math.ceil(0.9 * len(times)) - 1]
    return (f"exact {exact}/{len(times)}, empty {empty}, WER {errors}/{total} ({errors / total:.1%}), "
            f"median {statistics.median(times) * 1000:.0f} ms, p90 {p90 * 1000:.0f} ms, "
            f"RTF {sum(times) * 32000 / byte_count:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("server", help="Local Home Assistant origin, e.g. https://ha.example.org")
    parser.add_argument("entity", help="TinyASR STT entity ID")
    parser.add_argument("language", help="Language tag, e.g. cs")
    args = parser.parse_args()
    url = urlsplit(args.server)
    if (url.scheme not in ("http", "https") or not url.hostname or url.username is not None
            or url.path not in ("", "/") or url.query or url.fragment):
        parser.error("Use a server origin without credentials, path, query or fragment")
    if not args.entity.startswith("stt.") or not args.entity[4:].replace("_", "").isalnum():
        parser.error("Expected an stt entity ID")
    token = getpass.getpass(f"Home Assistant token for {url.netloc}: ")
    print(evaluate(clips(args.manifest),
                   lambda pcm: transcribe(url, args.entity, args.language, token, pcm)))


if __name__ == "__main__":
    main()

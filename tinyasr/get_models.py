"""Runs while the image is built: download the voice detector at a pinned revision and check it."""
import gzip, hashlib, os, urllib.request
BASE = "https://huggingface.co/TelegramMessenger/TinyASR/resolve/7a22af6ecb5b28aab96afb92be6b528b079a4d7d/models/"
FILES = """
f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31  silero_vad.onnx
"""
for line in FILES.strip().splitlines():
    want, name = line.split()
    data = gzip.decompress(urllib.request.urlopen(BASE + name + ".gz", timeout=120).read())
    if hashlib.sha256(data).hexdigest() != want:
        raise SystemExit(f"{name}: checksum mismatch")
    with open("/app/" + name, "wb") as f:
        f.write(data)
    print(name, len(data), flush=True)

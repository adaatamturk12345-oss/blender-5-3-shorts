"""Fetch the pinned Kokoro weights once. Verify bytes before loading."""
import hashlib
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
HASHES = {
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def weights():
    directory = ROOT / "models"
    directory.mkdir(exist_ok=True)
    for name, expected in HASHES.items():
        path = directory/name
        original = path.exists()
        tmp = path if original else path.with_suffix(".part")
        if not original:
            print("Downloading", name, flush=True)
            with urllib.request.urlopen(BASE+name, timeout=120) as src, tmp.open("wb") as dst:
                shutil.copyfileobj(src, dst)
        with tmp.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected model checksum: {tmp}")
        if not original:
            tmp.replace(path)
    return [str(directory/name) for name in HASHES]


if __name__ == "__main__":
    print(weights())

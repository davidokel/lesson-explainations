"""Fetch pinned optional speech assets from the Kokoro ONNX release."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {
    "model.onnx": (
        "kokoro-v1.0.int8.onnx",
        "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    ),
    "voices.bin": (
        "voices-v1.0.bin",
        "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
    ),
}


def main():
    folder = Path("out/models")
    folder.mkdir(parents=True, exist_ok=True)
    for name, (source, digest) in FILES.items():
        path = folder / name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            continue
        with urlopen(BASE + source, timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Download failed verification for " + name)
        path.write_bytes(data)
        print("Verified", path)


if __name__ == "__main__":
    main()

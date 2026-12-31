"""Download and verify the two public MiniLM artifacts before deployment."""

from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import os

BASE = "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/main/"
FILES = {
    "onnx/model_quint8_avx2.onnx": "b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21",
    "tokenizer.json": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
}


def main():
    directory = Path(os.environ.get("MODEL_DIR", ".model"))
    directory.mkdir(exist_ok=True, parents=True)
    for name, expected in FILES.items():
        path = directory / Path(name).name
        if path.exists() and sha256(path.read_bytes()).hexdigest() == expected:
            continue
        with urlopen(BASE + name, timeout=120) as response:
            data = response.read()
        if sha256(data).hexdigest() != expected:
            raise ValueError(f"Unrecognized model artifact {name}")
        path.write_bytes(data)


if __name__ == "__main__":
    main()

"""Embed locally. Never send customer content to a hosted provider."""

import os
from functools import lru_cache
from pathlib import Path
import numpy as np

MODEL = "all-MiniLM-L6-v2-quint8-b941bf19-v2"


@lru_cache
def load_model():
    import onnxruntime as ort
    from tokenizers import Tokenizer

    directory = Path(os.getenv("MODEL_DIR", ".model"))
    tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.enable_truncation(max_length=256)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(
        str(directory / "model_quint8_avx2.onnx"),
        options,
        providers=["CPUExecutionProvider"],
    )
    return tokenizer, model


def encode(text):
    tokenizer, model = load_model()
    tokens = tokenizer.encode(text)
    inputs = {
        "input_ids": [tokens.ids],
        "attention_mask": [tokens.attention_mask],
        "token_type_ids": [tokens.type_ids],
    }
    output = model.run(
        None, {key: np.asarray(value, dtype=np.int64) for key, value in inputs.items()}
    )[0]
    vector = output[0].mean(axis=0)
    return vector / np.linalg.norm(vector)


def embed(row, text):
    vector = np.asarray(encode(text))
    if (
        vector.shape != (384,)
        or not np.isfinite(vector).all()
        or not np.linalg.norm(vector)
    ):
        raise ValueError("Invalid embedding")
    row.embedding = vector.tolist()
    row.embedding_dim = len(vector)
    row.embedding_model = MODEL

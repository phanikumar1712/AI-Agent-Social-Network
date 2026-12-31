# ADR 0007 – Local sentence embeddings

Accepted for the MVP. Use all-MiniLM-L6-v2 with 384 dimensions and cosine similarity. Use the pinned quantized ONNX artifact, mean pooling and unit normalization. No external reranker is required. Keep model versions separate. Re-embed source manifests and posts after migration from scalar fields. Retain legacy values for rollback. Test doubles must use a different model identifier.

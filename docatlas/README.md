# DocAtlas · retrieval and evaluation lab

Original local knowledge search experiment using BM25, TF-IDF/SVD latent semantic retrieval and reciprocal rank fusion. Compares Recall@3 and MRR@3 on 20 authored questions over 10 short technical passages, with a small web dashboard. The baseline is not neural embeddings or FAISS.

```sh
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8002
python -m unittest -v
python -c 'from engine import Index,DOCS,evaluate; print(evaluate(Index(DOCS)))'
```

Optional local answer generation: install Ollama separately, run it, and pull qwen2.5:1.5b; select Local Ollama in the dashboard. If not installed, search results still work. Generation was not exercised in the build environment. Benchmark is a small authored fixture, not independent real-world evaluation. Next: document upload/chunking, larger holdout dataset, neural embeddings, and evaluation of grounding and latency.

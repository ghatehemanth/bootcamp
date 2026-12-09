from sentence_transformers import CrossEncoder

MODEL_NAME = "BAAI/bge-reranker-v2-m3"


def load_reranker():
    model = CrossEncoder(MODEL_NAME)
    return model


def rerank(query, candidates, model, top_k=5):
    pairs = [
        [query, result["payload"]["content"]]
        for _, result in candidates
    ]

    scores = model.predict(pairs)

    ranked_results = sorted(
        zip(candidates, scores),
        key=lambda item: item[1],
        reverse=True
    )

    results = []

    for (chunk_id, result), score in ranked_results[:top_k]:
        results.append({
            "chunk_id": chunk_id,
            "score": float(score),
            "payload": result["payload"]
        })

    return results
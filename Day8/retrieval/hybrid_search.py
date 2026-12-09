from retrieval.dense_search import load_retriever, search as dense_search
from retrieval.bm25_search import load_chunks, build_index, search as bm25_search
from retrieval.reranker import load_reranker, rerank


def reciprocal_rank_fusion(dense_results, bm25_results, k=60, top_k=5):
    fused = {}

    # Process dense search rankings
    for rank, result in enumerate(dense_results, start=1):
        chunk_id = result.id

        if chunk_id not in fused:
            fused[chunk_id] = {
                "rrf_score": 0,
                "payload": result.payload
            }

        fused[chunk_id]["rrf_score"] += 1 / (k + rank)

    # Process BM25 rankings
    for rank, result in enumerate(bm25_results, start=1):
        chunk_id = result["chunk_id"]

        if chunk_id not in fused:
            fused[chunk_id] = {
                "rrf_score": 0,
                "payload": result
            }

        fused[chunk_id]["rrf_score"] += 1 / (k + rank)

    # Sort by combined RRF score
    ranked_results = sorted(
        fused.items(),
        key=lambda item: item[1]["rrf_score"],
        reverse=True
    )

    return ranked_results[:top_k]


def main():
    query = "What happens if I return a library book late?"

    # Load the same heading-based chunks for BM25
    chunks = load_chunks()
    bm25 = build_index(chunks)

    # Load dense retriever
    model, client = load_retriever()

    # Retrieve top 20 from both systems
    dense_results = dense_search(query, model, client, top_k=20)
    bm25_results = bm25_search(query, bm25, chunks, top_k=20)

    # Fuse rankings
    hybrid_results = reciprocal_rank_fusion(
        dense_results,
        bm25_results,
        top_k=20
    )

    reranker_model = load_reranker()

    reranked_results = rerank(
        query,
        hybrid_results,
        reranker_model,
        top_k=5
    )

    print(f"\nQUERY: {query}")
    print("=" * 70)

    for rank, result in enumerate(reranked_results, start=1):
        payload = result["payload"]

        print(f"\nRank {rank} | Chunk ID: {result['chunk_id']}")
        print(f"Reranker Score: {result['score']:.6f}")
        print(f"Source: {payload['source']}")
        print(f"Page: {payload['page']}")
        print(f"Heading: {payload.get('heading')}")
        print(f"Content: {payload['content'][:200]}")
    client.close()


if __name__ == "__main__":
    main()
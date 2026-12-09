import json
from pathlib import Path

from retrieval.bm25_search import load_chunks, build_index, search as bm25_search
from retrieval.dense_search import load_retriever, search as dense_search
from retrieval.hybrid_search import reciprocal_rank_fusion
from retrieval.reranker import load_reranker, rerank

QUESTIONS_FILE = Path("data/evaluation_questions.json")

TOP_K = 5
CANDIDATE_K = 20


def is_relevant(result, question):
    payload = result.payload if hasattr(result, "payload") else result

    return (
        payload["source"] == question["expected_source"]
        and payload["page"] in question["expected_pages"]
    )


def main():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    chunks = load_chunks()
    bm25 = build_index(chunks)

    model, client, collection_name = load_retriever(
        collection_name="day8_heading_chunks",
        model_type="english"
    )
    reranker_model = load_reranker()

    print(f"Loaded {len(questions)} evaluation questions")
    print(f"Loaded {len(chunks)} heading-based chunks")

    totals = {
        "Dense": 0,
        "BM25": 0,
        "Hybrid": 0,
        "Hybrid + Rerank": 0
    }

    for question in questions:
        query = question["question"]

        dense_results = dense_search(
            query, model, client, collection_name, top_k=CANDIDATE_K
        )

        bm25_results = bm25_search(
            query, bm25, chunks, top_k=CANDIDATE_K
        )

        hybrid_results = reciprocal_rank_fusion(
            dense_results,
            bm25_results,
            top_k=CANDIDATE_K
        )

        reranked_results = rerank(
            query,
            hybrid_results,
            reranker_model,
            top_k=TOP_K
        )

        dense_hit = any(
            is_relevant(result, question)
            for result in dense_results[:TOP_K]
        )

        bm25_hit = any(
            is_relevant(result, question)
            for result in bm25_results[:TOP_K]
        )

        hybrid_hit = any(
            is_relevant(result["payload"], question)
            for _, result in hybrid_results[:TOP_K]
        )

        reranked_hit = any(
            is_relevant(result["payload"], question)
            for result in reranked_results
        )

        totals["Dense"] += dense_hit
        totals["BM25"] += bm25_hit
        totals["Hybrid"] += hybrid_hit
        totals["Hybrid + Rerank"] += reranked_hit

        print(
            f"Q{question['query_id']}: "
            f"Dense={'HIT' if dense_hit else 'MISS'} | "
            f"BM25={'HIT' if bm25_hit else 'MISS'} | "
            f"Hybrid={'HIT' if hybrid_hit else 'MISS'}"
            f" | Reranked={'HIT' if reranked_hit else 'MISS'}"
        )

    print("\n===== HIT@5 SUMMARY =====")

    for method, hits in totals.items():
        percentage = hits / len(questions) * 100
        print(f"{method}: {hits}/{len(questions)} ({percentage:.1f}%)")

    client.close()


if __name__ == "__main__":
    main()
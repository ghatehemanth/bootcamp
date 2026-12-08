
import json
from pathlib import Path

from qdrant_client import QdrantClient
from ingest.embed import load_model

QUESTIONS_FILE = Path("data/evaluation_questions.json")
COLLECTIONS = {
    "fixed": "day8_fixed_chunks",
    "heading": "day8_heading_chunks",
}

TOP_K = 3



def load_questions():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)



def retrieve_chunks(client, collection_name, query_embedding):
    results = client.query_points(
        collection_name=collection_name,
        query=query_embedding.tolist(),
        limit=TOP_K,
        with_payload=True,
    )

    return results.points



def evaluate_collection(client, model, questions, collection_name):
    hits = 0

    for question in questions:
        query_embedding = model.encode(question["question"])

        results = retrieve_chunks(
            client,
            collection_name,
            query_embedding
        )

        expected_source = question["expected_source"]
        expected_pages = question["expected_pages"]

        found = any(
            point.payload["source"] == expected_source
            and point.payload["page"] in expected_pages
            for point in results
        )

        if found:
            hits += 1


        else:
            print("  Expected:", expected_source, expected_pages)

            for rank, point in enumerate(results, start=1):
                payload = point.payload

                print(
                    f"  Rank {rank}: "
                    f"Source={payload['source']}, "
                    f"Page={payload['page']}, "
                    f"Score={point.score:.4f}, "
                    f"Heading={payload.get('heading')}"
                )
                print(f"  Content: {payload['content'][:350]}")


        print(
            f"Q{question['query_id']}: "
            f"{'HIT' if found else 'MISS'}"
        )

    hit_rate = (hits / len(questions)) * 100

    print(f"\nHit@{TOP_K}: {hits}/{len(questions)} ({hit_rate:.1f}%)")

    return hits, hit_rate



def main():
    questions = load_questions()
    model = load_model()

    client = QdrantClient(path="./qdrant_storage")

    for strategy, collection_name in COLLECTIONS.items():
        print(f"\n{'=' * 45}")
        print(f"Evaluating: {strategy.upper()} strategy")
        print(f"{'=' * 45}")

        evaluate_collection(
            client,
            model,
            questions,
            collection_name
        )

    client.close()


if __name__ == "__main__":
    main()

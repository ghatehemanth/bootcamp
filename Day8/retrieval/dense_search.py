from qdrant_client import QdrantClient
from ingest.embed import load_model


def load_retriever(
    collection_name="day8_heading_chunks",
    model_type="english"
):
    model = load_model(model_type)

    client = QdrantClient(path="./qdrant_storage")

    return model, client, collection_name


def search(query, model, client, collection_name, top_k=20):
    query_embedding = model.encode(query).tolist()

    results = client.query_points(
        collection_name=collection_name,
        query=query_embedding,
        limit=top_k,
        with_payload=True,
    ).points

    return results


def main():
    queries = [
        "What happens if I return a library book late?",
        "How much is the fine for overdue books?",
        "How can students become library members?",
        "What are the library opening hours?",
        "Can I borrow books without my identity card?"
    ]

    model, client, collection_name = load_retriever()

    for query in queries:
        print(f"\n{'=' * 70}")
        print(f"QUERY: {query}")
        print('=' * 70)

        results = search(query, model, client, collection_name)

        for rank, result in enumerate(results, start=1):
            payload = result.payload

            print(f"\nRank {rank} | Score: {result.score:.4f}")
            print(f"Source: {payload['source']}")
            print(f"Page: {payload['page']}")
            print(f"Heading: {payload.get('heading')}")
            print(f"Content: {payload['content'][:200]}")

    client.close()


if __name__ == "__main__":
    main()
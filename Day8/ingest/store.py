from qdrant_client import QdrantClient, models


def store_chunks(chunks, embeddings, collection_name):
    client = QdrantClient(path="./qdrant_storage")

    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)

    client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    points = []

    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        points.append(
            models.PointStruct(
                id=index,
                vector=embedding.tolist(),
                payload={
                    **chunk,
                }
            )
        )

    client.upsert(
        collection_name=collection_name,
        points=points
    )

    print(f"Stored {len(points)} chunks in '{collection_name}'")

    client.close()
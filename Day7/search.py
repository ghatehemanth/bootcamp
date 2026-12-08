
import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

# 1. Load test questions
with open("data/test_queries.json", "r", encoding="utf-8") as file:
    test_queries = json.load(file)

# 2. Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# 3. Connect to existing Qdrant database
client = QdrantClient(path="./qdrant_storage")

collection_name = "student_faqs"

# 4. Search each test question
hits = 0
k = 3

for test in test_queries:

    question = test["question"]
    expected_id = test["expected_faq_id"]

    # Convert query into an embedding
    query_vector = model.encode(question).tolist()

    # Retrieve top-k similar FAQs
    results = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=k,
        with_payload=True
    ).points

    retrieved_ids = [point.payload["faq_id"] for point in results]

    # Check whether expected FAQ appears in top-k
    found = expected_id in retrieved_ids

    if found:
        hits += 1

    print("\n" + "=" * 60)
    print(f"Question: {question}")
    print(f"Expected FAQ ID: {expected_id}")
    print(f"Found in top {k}: {found}")

    for rank, result in enumerate(results, start=1):
        print(f"\nRank {rank}")
        print(f"FAQ ID: {result.payload['faq_id']}")
        print(f"Question: {result.payload['question']}")
        print(f"Score: {result.score:.4f}")
        print(f"Answer: {result.payload['answer']}")

# 5. Calculate hit-rate@3
hit_rate = (hits / len(test_queries)) * 100

print("\n" + "=" * 60)
print(f"Hits: {hits}/{len(test_queries)}")
print(f"Hit-rate@{k}: {hit_rate:.2f}%")

client.close()

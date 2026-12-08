
import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

# 1. Load FAQ dataset
with open("data/faqs.json", "r", encoding="utf-8") as file:
    faqs = json.load(file)

# 2. Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# 3. Generate embeddings for FAQ questions
questions = [faq["question"] for faq in faqs]
embeddings = model.encode(questions)

# 4. Connect to local Qdrant storage
client = QdrantClient(path="./qdrant_storage")

# 5. Create collection
collection_name = "student_faqs"

if client.collection_exists(collection_name):
    client.delete_collection(collection_name)

client.create_collection(
    collection_name=collection_name,
    vectors_config=models.VectorParams(
        size=384,
        distance=models.Distance.COSINE
    )
)

# 6. Store embeddings and FAQ information
points = []

for faq, embedding in zip(faqs, embeddings):
    points.append(
        models.PointStruct(
            id=faq["id"],
            vector=embedding.tolist(),
            payload={
                "faq_id": faq["id"],
                "question": faq["question"],
                "answer": faq["answer"]
            }
        )
    )

client.upsert(
    collection_name=collection_name,
    points=points
)

print(f"Successfully stored {len(points)} FAQs in Qdrant!")

client.close()

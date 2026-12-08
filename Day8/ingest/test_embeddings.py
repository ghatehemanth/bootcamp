from ingest.embed import load_model, generate_embeddings

chunks = [
    {"content": "Students must carry their identity cards during examinations."},
    {"content": "Examination results will be announced by the university."}
]

model = load_model()
embeddings = generate_embeddings(model, chunks)

print(f"Number of embeddings: {len(embeddings)}")
print(f"Dimensions per embedding: {len(embeddings[0])}")
print(f"First embedding preview: {embeddings[0][:5]}")
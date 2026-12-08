from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"


def load_model():
    return SentenceTransformer(MODEL_NAME)


def generate_embeddings(model, chunks):
    contents = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(contents)

    return embeddings
from sentence_transformers import SentenceTransformer

MODELS = {
    "english": "all-MiniLM-L6-v2",
    "multilingual": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
}


def load_model(model_type="english"):
    model_name = MODELS[model_type]
    return SentenceTransformer(model_name)


def generate_embeddings(model, chunks):
    contents = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(contents)

    return embeddings
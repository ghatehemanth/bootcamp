
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
MIN_CHUNK_SIZE = 100


def fixed_size_chunk(pages):
    chunks = []

    for page in pages:
        text = page["text"]

        start = 0

        while start < len(text):
            end = start + CHUNK_SIZE

            chunk_text = text[start:end]

            if len(chunk_text.strip()) >= MIN_CHUNK_SIZE:
                chunks.append({
                    "source": page["source"],
                    "page": page["page"],
                    "content": chunk_text,
                    "chunk_size": len(chunk_text),
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks

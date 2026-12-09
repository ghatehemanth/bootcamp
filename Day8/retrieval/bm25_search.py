from pathlib import Path
from rank_bm25 import BM25Okapi

from ingest.parse_pdfs import parse_pdf
from ingest.heading_chunking import heading_based_chunk

PDF_DIR = Path("data/pdfs")


def load_chunks():
    all_pages = []

    for pdf_path in PDF_DIR.glob("*.pdf"):
        all_pages.extend(parse_pdf(pdf_path))

    return heading_based_chunk(all_pages)


def tokenize(text):
    return text.lower().split()


def build_index(chunks):
    tokenized_chunks = [
        tokenize(chunk["content"])
        for chunk in chunks
    ]

    return BM25Okapi(tokenized_chunks)


def search(query, bm25, chunks, top_k=20):
    tokenized_query = tokenize(query)

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        (i for i, score in enumerate(scores) if score > 0),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:
        results.append({
            "score": scores[index],
            "chunk_id": index,
            "source": chunks[index]["source"],
            "page": chunks[index]["page"],
            "heading": chunks[index]["heading"],
            "content": chunks[index]["content"]
        })

    return results


if __name__ == "__main__":
    chunks = load_chunks()
    bm25 = build_index(chunks)

    queries = [
    "What happens if I return a library book late?",
    "How much is the fine for overdue books?",
    "How can students become library members?",
    "What are the library opening hours?",
    "Can I borrow books without my identity card?"
]

    for query in queries:
        print(f"\n{'=' * 70}")
        print(f"QUERY: {query}")
        print('=' * 70)

        results = search(query, bm25, chunks)

        for rank, result in enumerate(results, start=1):
            print(
                f"\nRank {rank} | Score: {result['score']:.4f}"
            )
            print(f"Source: {result['source']}")
            print(f"Page: {result['page']}")
            print(f"Heading: {result['heading']}")
            print(f"Content: {result['content'][:200]}")

        results = search(query, bm25, chunks)

 
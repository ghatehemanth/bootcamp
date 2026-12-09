
import argparse
from pathlib import Path

from ingest.parse_pdfs import parse_pdf
from ingest.chunking import fixed_size_chunk
from ingest.heading_chunking import heading_based_chunk
from ingest.embed import load_model, generate_embeddings
from ingest.store import store_chunks

PDF_DIR = Path("data/pdfs")


def load_pages():
    all_pages = []

    for pdf_path in PDF_DIR.glob("*.pdf"):
        all_pages.extend(parse_pdf(pdf_path))

    return all_pages


def create_chunks(pages, strategy):
    if strategy == "fixed":
        return fixed_size_chunk(pages)

    elif strategy == "heading":
        return heading_based_chunk(pages)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--strategy",
        choices=["fixed", "heading"],
        default="fixed",
        help="Chunking strategy to use",
    )

    parser.add_argument(
        "--model",
        choices=["english", "multilingual"],
        default="english",
        help="Embedding model to use",
    )

    args = parser.parse_args()

    pages = load_pages()
    chunks = create_chunks(pages, args.strategy)

    model = load_model(args.model)
    embeddings = generate_embeddings(model, chunks)

    collection_name = f"day9_{args.model}_{args.strategy}_chunks"

    store_chunks(chunks, embeddings, collection_name)

    print(f"Strategy: {args.strategy}")
    print(f"Pages loaded: {len(pages)}")
    print(f"Chunks generated: {len(chunks)}")

    if chunks:
        sizes = [chunk["chunk_size"] for chunk in chunks]

        print(f"Average chunk size: {sum(sizes) / len(sizes):.2f}")
        print(f"Maximum chunk size: {max(sizes)}")


if __name__ == "__main__":
    main()

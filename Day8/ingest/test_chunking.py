from ingest.heading_chunking import heading_based_chunk
from pathlib import Path

from ingest.parse_pdfs import parse_pdf
from ingest.chunking import fixed_size_chunk

PDF_DIR = Path("data/pdfs")


def main():
    all_pages = []

    for pdf_path in PDF_DIR.glob("*.pdf"):
        all_pages.extend(parse_pdf(pdf_path))

    chunks = fixed_size_chunk(all_pages)

    print(f"Total pages: {len(all_pages)}")
    print(f"Total chunks: {len(chunks)}")

    print("\nFirst chunk:")
    print(f"Source: {chunks[0]['source']}")
    print(f"Page: {chunks[0]['page']}")
    print(f"Size: {chunks[0]['chunk_size']} characters")
    print(f"Content:\n{chunks[0]['content']}")

    print("\nChunk size statistics:")
    sizes = [chunk["chunk_size"] for chunk in chunks]

    print(f"Minimum: {min(sizes)}")
    print(f"Maximum: {max(sizes)}")
    print(f"Average: {sum(sizes) / len(sizes):.2f}")

    heading_chunks = heading_based_chunk(all_pages)

    print(f"\nHeading-based chunks: {len(heading_chunks)}")

    print("\nFirst heading-based chunk:")
    print(f"Source: {heading_chunks[0]['source']}")
    print(f"Page: {heading_chunks[0]['page']}")
    print(f"Heading: {heading_chunks[0]['heading']}")
    print(f"Size: {heading_chunks[0]['chunk_size']} characters")
    print(f"Content:\n{heading_chunks[0]['content']}")
    sizes = [chunk["chunk_size"] for chunk in heading_chunks]
    
    print("\nHeading chunk statistics:")
    print(f"Minimum: {min(sizes)}")
    print(f"Maximum: {max(sizes)}")
    print(f"Average: {sum(sizes) / len(sizes):.2f}")

    print("\nFirst 15 detected headings:")
    for chunk in heading_chunks:
        if chunk["heading"] is not None:
            print(f"{chunk['source']} | Page {chunk['page']} | {chunk['heading']}")

            if sum(1 for c in heading_chunks[:heading_chunks.index(chunk) + 1] if c["heading"] is not None) >= 15:
                break

    print("\nChunks smaller than 100 characters:")
    for chunk in heading_chunks:
        if chunk["chunk_size"] < 100:
            print(
                f"\n{chunk['source']} | Page {chunk['page']} "
                f"| Heading: {chunk['heading']}"
            )
            print(repr(chunk["content"]))

    print("\nChunks larger than 1500 characters:")
    for chunk in heading_chunks:
        if chunk["chunk_size"] > 1500:
            print(
                f"\n{chunk['source']} | Page {chunk['page']} "
                f"| Heading: {chunk['heading']} "
                f"| Size: {chunk['chunk_size']}"
            )

    print("\n\nFirst 5 heading-based chunks:")

    for chunk in heading_chunks[:5]:
        print(f"\nHeading: {chunk['heading']}")
        print(f"Page: {chunk['page']}")
        print(f"Size: {chunk['chunk_size']}")
        print(chunk["content"][:300])


if __name__ == "__main__":
    main()

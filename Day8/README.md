# Day 8 – PDF Ingestion Pipeline

## Overview

Built a PDF ingestion pipeline that parses three university manuals and policies, extracts text and tables, applies two chunking strategies, generates embeddings, and stores the resulting chunks in Qdrant.

## Project Structure

- `data/pdfs/` – Source PDF documents
- `data/evaluation_questions.json` – 10 retrieval evaluation questions
- `ingest/parse_pdfs.py` – Extracts text and tables using PyMuPDF
- `ingest/chunking.py` – Fixed-size chunking with overlap
- `ingest/heading_chunking.py` – Heading-based chunking
- `ingest/embed.py` – Generates embeddings using `all-MiniLM-L6-v2`
- `ingest/store.py` – Stores chunks and metadata in Qdrant
- `ingest/pipeline.py` – Runs the ingestion pipeline
- `ingest/evaluate.py` – Evaluates retrieval using Hit@3
- `comparison.md` – Compares both chunking strategies

## Requirements

Dependencies are managed through the root project's `uv` environment.

## Usage

Run the fixed-size chunking pipeline:

```powershell
uv run python -m ingest.pipeline --strategy fixed
```

Run the heading-based chunking pipeline:

```powershell
uv run python -m ingest.pipeline --strategy heading
```

Evaluate both strategies:

```powershell
uv run python -m ingest.evaluate
```

## Results

| Metric | Fixed-size | Heading-based |
|---|---:|---:|
| Chunks generated | 344 | 270 |
| Average chunk size | 835.28 | 911.89 |
| Hit@3 | 80% | 80% |

See [comparison.md](comparison.md) for detailed observations and limitations.
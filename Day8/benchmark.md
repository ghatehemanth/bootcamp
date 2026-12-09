# Day 9 — Retrieval Benchmark

## 1. Objective

Evaluate and compare four retrieval approaches for searching student-related PDF documents:

- Dense retrieval
- BM25 keyword retrieval
- Hybrid retrieval using Reciprocal Rank Fusion (RRF)
- Hybrid retrieval followed by a cross-encoder reranker

The evaluation uses heading-based chunks extracted from three student-related PDFs.

## 2. Dataset and Configuration

| Parameter | Value |
|---|---|
| PDF documents | 3 |
| Total pages | 130 |
| Heading-based chunks | 270 |
| Average chunk size | 911.89 |
| Maximum chunk size | 1,500 |
| Dense embedding model (English) | all-MiniLM-L6-v2 |
| Dense embedding model (multilingual) | paraphrase-multilingual-MiniLM-L12-v2 |
| BM25 library | rank-bm25 |
| Reranker | BAAI/bge-reranker-v2-m3 |
| RRF constant (k) | 60 |
| Candidate retrieval | Top 20 |
| Final evaluation | Hit@5 |

## 3. Retrieval Methods

### Dense Retrieval

Uses sentence-transformer embeddings to represent document chunks and queries as vectors. Qdrant retrieves the most semantically similar chunks using cosine similarity.

### BM25 Retrieval

Uses keyword matching and term-frequency statistics to rank document chunks according to their relevance to the query.

### Hybrid Retrieval (RRF)

Combines dense and BM25 rankings using Reciprocal Rank Fusion.

RRF combines rankings rather than directly comparing the original similarity and BM25 scores.

### Hybrid + Reranker

The hybrid retriever first produces 20 candidate chunks. A cross-encoder then evaluates each query-document pair and reranks the candidates. The top 5 are used for evaluation.

## 4. English-Only Benchmark

The first evaluation used 10 English queries against the English embedding collection.

| Retrieval Method | Hits | Hit@5 |
|---|---:|---:|
| Dense | 10/10 | 100% |
| BM25 | 5/10 | 50% |
| Hybrid (RRF) | 9/10 | 90% |
| Hybrid + Rerank | 10/10 | 100% |

### Observations

- Dense retrieval achieved 100% Hit@5.
- BM25 achieved 50%, indicating that keyword matching alone missed several relevant queries.
- Hybrid retrieval achieved 90%.
- The reranker improved hybrid retrieval to 100%.

## 5. Mixed Tamil/English Benchmark

A second evaluation used 10 queries: 5 English and 5 Tamil.

The multilingual embedding model was used for dense retrieval, while the same BM25 and multilingual cross-encoder reranker were used.

| Retrieval Method | Hits | Hit@5 |
|---|---:|---:|
| Dense | 4/10 | 40% |
| BM25 | 2/10 | 20% |
| Hybrid (RRF) | 4/10 | 40% |
| Hybrid + Rerank | 6/10 | 60% |

### English vs Tamil Breakdown

| Retrieval Method | English (5) | Tamil (5) |
|---|---:|---:|
| Dense | 4/5 | 0/5 |
| BM25 | 2/5 | 0/5 |
| Hybrid (RRF) | 4/5 | 0/5 |
| Hybrid + Rerank | 5/5 | 1/5 |

### Observations

- BM25 struggled with Tamil queries because the source documents are primarily in English and keyword overlap is limited.
- The multilingual embedding model did not retrieve the expected chunks for any of the five Tamil queries.
- Hybrid retrieval performed well on the English queries but did not improve Tamil retrieval.
- The cross-encoder reranker recovered one Tamil query (Q9), improving the overall mixed-language Hit@5 from 40% to 60%.

## 6. Comparison and Findings

The English-only benchmark achieved substantially better results than the mixed-language benchmark.

The multilingual model and reranker did not consistently retrieve the expected English document passages when given Tamil queries.

This suggests that multilingual model support alone does not guarantee reliable cross-lingual retrieval. Further investigation into embedding quality, query formulation, document language, and retrieval configuration would be useful.

The reranker provided the best overall result on the mixed-language benchmark, improving Hit@5 by 20 percentage points over hybrid retrieval.

**Important evaluation limitation:** The English-only and mixed-language benchmarks use different query sets. Therefore, their scores are useful for observing system performance across the two test sets, but they are not a controlled comparison of language alone. Each benchmark contains only 10 queries, so the results should be interpreted as a small-scale evaluation.

## 7. Conclusion

The implementation successfully combines dense retrieval, BM25, Reciprocal Rank Fusion, and cross-encoder reranking.

The English-only evaluation achieved 100% Hit@5 with hybrid retrieval and reranking. The mixed-language evaluation achieved 60% Hit@5 with hybrid retrieval and reranking.

The experiment demonstrates the benefits of combining retrieval methods while also identifying cross-lingual retrieval as an area requiring further improvement.
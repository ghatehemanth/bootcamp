
# Chunking Strategy Comparison

## Dataset

- Documents: 3 PDF manuals/policies
- Total pages: 130
- Embedding model: all-MiniLM-L6-v2
- Vector database: Qdrant
- Evaluation questions: 10
- Retrieval metric: Hit@3

## Results

| Metric | Fixed-size | Heading-based |
|---|---:|---:|
| Chunks generated | 344 | 270 |
| Average chunk size | 835.28 | 911.89 |
| Maximum chunk size | 1000 | 1500 |
| Hit@3 | 80% (8/10) | 80% (8/10) |

## Observations

- Both strategies achieved the same overall Hit@3 score.
- Fixed-size chunking produced more, smaller chunks.
- Heading-based chunking preserved section context and produced fewer chunks.
- Heading-based chunking retrieved the ragging punishment section more effectively because the information was contained in a focused chunk.
- Both strategies failed to retrieve the expected results-declaration page in the top three results.
- Heading-based chunking retrieved a different page containing the correct attendance percentage, but our strict expected-page metric counted it as a miss.

## Limitations

- Heading detection uses heuristics and may misclassify some numbered lines.
- Page-level Hit@3 does not fully measure whether a retrieved chunk answers the question.
- Only 10 evaluation questions were used.
- Retrieval quality depends on both chunking and embedding similarity.

## Conclusion

Both strategies achieved 80% Hit@3 on this dataset. Heading-based chunking generated fewer chunks and preserved section context, while fixed-size chunking provided more uniform chunk lengths. Neither strategy was universally better in this experiment.

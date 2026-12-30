# Modular RAG Engine

A search engine for any knowledge base or collection of documents. The engine is modular and can be ported to different knowledge bases or subject matter.

## How It Works

A user asks a question and the engine brings forward the relevant literature, with the source cited.

## Evaluation

Tested on 532 legal questions with known correct cases from [CanLegalRAGBench](https://huggingface.co/datasets/UBC-VL/CanLegalRAGBench), a benchmark by researchers at the University of British Columbia:

MRR (Mean Reciprocal Rank) measures how high the first correct case appears, from 0 to 1.

| Passages | Search | Reranker | Case score | Correct cases in top 5 | MRR |
|---|---|---|---|---|---|
| One numbered paragraph each (~520 characters) | nomic-embed-text | None | Best passage | 69.7% | 0.507 |
| One numbered paragraph each (~520 characters) | nomic-embed-text | MiniLM | Best passage | 68.2% | 0.475 |
| Neighbouring paragraphs joined up to 2,000 characters | nomic-embed-text | None | Best passage | 71.2% | 0.498 |
| Neighbouring paragraphs joined up to 2,000 characters | litil-embed-0.6b (legal) | None | Best passage | 71.2% | 0.525 |
| Neighbouring paragraphs joined up to 2,000 characters | Octen-Embedding-0.6B | None | Best passage | 74.6% | 0.530 |
| Neighbouring paragraphs joined up to 2,000 characters | Octen-Embedding-0.6B | MiniLM | Best passage | 71.6% | 0.518 |
| Paragraphs joined within sections (heading words), up to 2,000 characters | Octen-Embedding-0.6B | None | Best passage | 74.4% | 0.525 |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | Octen-Embedding-0.6B | None | Best passage | 74.2% | 0.521 |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | Octen-Embedding-0.6B | None | Best 3 passages | 75.0% | 0.528 |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | **Octen-Embedding-0.6B** | None | **Best 5 passages** | **75.6%** | **0.534** |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | Keywords only (Postgres ts_rank) | None | Best passage | 53.6% | 0.373 |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | Octen + keywords (RRF, equal weights) | None | Best 5 passages | 72.7% | 0.508 |
| Paragraphs joined within sections (heading shape, wrapped text skipped), up to 2,000 characters | Octen + keywords (RRF, 70/30) | None | Best 5 passages | 75.4% | 0.528 |

**Findings**

- Applying MiniLM reranker made results slightly worse, possibly due to long and domain-specific test questions vs general knowledge it was trained on.
- Grouping neighbouring paragraphs (<= 2,000 characters) offered greater context and improved 'top 5' results.
- A legal-specific model (litil) did not beat its general-purpose parent (Octen) on Canadian case law, possibly because of litil being trained on US, German, and Chinese law and then being tested on Canadian law. (similar, yet different enough)
- Keeping groups within document sections made no measurable difference to accuracy, but is worthwhile for cleaner citations later.
- Hybrid search made results worse when both dense and sparse (keyword) search were equal. Weighting Octen 70/30 against keywords brought it level, with a small gain in the top 10.

## Current Libraries

- Canadian case law

## Trust score

Every answer gets a score from 0 to 100, built only from measured signals, never the model's opinion of itself:

1. **Source strength:** how closely the best passage matches the question (cosine similarity). Calibrated on the 532 benchmark questions:

| Best similarity | Correct case in top 5 |
|---|---|
| 0.447 to 0.580 | 60.4% |
| 0.580 to 0.621 | 70.8% |
| 0.621 to 0.651 | 76.4% |
| 0.651 to 0.684 | 81.1% |
| 0.684 to 0.808 | 88.0% |

2. **Quote check:** code checks that every quote appears word for word in the source it cites, within the cited paragraphs. Any failed quote, or an answer with no quotes, caps the score at 40.

## Status

Search and evaluation are working. Chatbot, Docker packaging and a live demo are next. The engine should provide built-in evaluation on its ongoing accuracy.

## Built With

Python, PostgreSQL with pgvector, and Docker.

## Limitations

- Because of how the paragraph splitter counts numbers (law library), quoted paragraphs from another case can occasionally be mistaken for the next paragraph.
- The trust score checks sources and quotes, not reasoning: an answer can quote correctly but draw a conclusion the quotes don't support. *Planned: a second model to check conclusions against the quotes*
- Chronology isn't considered yet: older cases may describe law that has since changed (for example, cannabis rules before legalization in 2018).

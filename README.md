# Modular RAG Engine

A search engine for any knowledge base or collection of documents. The engine is modular and can be ported to different knowledge bases or subject matter.

## How It Works

A user asks a question and the engine brings forward the relevant literature, with the source cited.

## Evaluation

Tested on 532 legal questions with known correct cases from [CanLegalRAGBench](https://huggingface.co/datasets/UBC-VL/CanLegalRAGBench), a benchmark by researchers at the University of British Columbia:

| Passages | Embedding model | Reranker | Correct case in top 5 | MRR |
|---|---|---|---|---|
| Single paragraphs | nomic-embed-text | None | 69.7% | 0.507 |
| Single paragraphs | nomic-embed-text | MiniLM | 68.2% | 0.475 |
| Grouped paragraphs | nomic-embed-text | None | 71.2% | 0.498 |
| Grouped paragraphs | litil-embed-0.6b (legal) | None | 71.2% | 0.525 |
| Grouped paragraphs | **Octen-Embedding-0.6B** | None | **74.6%** | **0.530** |

MRR measures how high the first correct case appears, from 0 to 1.

**Findings**

- The MiniLM reranker made results slightly worse, likely because it was trained on short web searches rather than long legal questions.
- Grouping neighbouring paragraphs (up to 2,000 characters) halved the number of passages with similar accuracy.
- A legal-specific model (litil) did not beat its general-purpose parent (Octen) on Canadian case law. Its training data has little common-law case law.

## Current Libraries

- Canadian case law

## Status

Search and evaluation are working. Chatbot, Docker packaging and a live demo are next. The engine should provide built-in evaluation on its ongoing accuracy.

## Built With

Python, PostgreSQL with pgvector, and Docker.

## Limitations

Given Law cases paragraph splitter logic, quoted paragraphs from another case can occasionally be mistaken for the next paragraph. This may affect up to 3% of documents.
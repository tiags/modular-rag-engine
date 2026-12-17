# Modular RAG Engine

A search engine for any knowledge base or collection of documents. The engine is modular and can be ported to different knowledge bases or subject matter.

## How It Works

A user asks a question and the engine brings forward the relevant literature, with the source cited.

## Evaluation

Tested on 532 legal questions with known correct cases from [CanLegalRAGBench](https://huggingface.co/datasets/UBC-VL/CanLegalRAGBench), a benchmark by researchers at the University of British Columbia:

| Version | Correct case in top 5 | MRR |
|---|---|---|
| Baseline | 69.7% | 0.507 |
| With MiniLM reranker | 68.2% | 0.475 |

MRR measures how high the first correct case appears, from 0 to 1.

## Current Libraries

- Canadian case law

## Status

Search and evaluation are working. Chatbot, Docker packaging and a live demo are next. The engine should provide built-in evaluation on its ongoing accuracy.

## Built With

Python, PostgreSQL with pgvector, and Docker.

## Limitations

Given Law cases paragraph splitter logic, quoted paragraphs from another case can occasionally be mistaken for the next paragraph. This may affect up to 3% of documents.
# Modular RAG Engine

A search engine for any knowledge base or collection of documents. The engine is modular and can be ported to different knowledge bases or subject matter.

## How It Works

A user asks a question and the engine brings forward the relevant literature, with the source cited.

## Evaluation

The engine also provides built-in evaluation on its ongoing accuracy.

## Current Libraries

- Canadian case law

## Status

In progress. The database is running, and the search engine is next.

## Built With

Python, PostgreSQL with pgvector, and Docker.

## Limitations

Given Law cases paragraph splitter logic, quoted paragraphs from another case can occasionally be mistaken for the next paragraph. This may affect up to 3% of documents.
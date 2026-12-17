"""Turn text into vectors with a local embedding model."""

import ollama

EMBEDDING_MODEL = "nomic-embed-text"


def embed_passages(passage_texts):
    """Return one vector for each passage."""
    prefixed_texts = [f"search_document: {text}" for text in passage_texts]
    return ollama.embed(model=EMBEDDING_MODEL, input=prefixed_texts).embeddings


def embed_question(question_text):
    """Return the vector for one question."""
    prefixed_text = f"search_query: {question_text}"
    return ollama.embed(model=EMBEDDING_MODEL, input=prefixed_text).embeddings[0]

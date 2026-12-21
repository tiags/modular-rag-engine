"""Turn text into vectors with a local embedding model."""

import ollama
from functools import cache

EMBEDDING_MODEL = "nomic-embed-text"


def embed_passages(passage_texts):
    """Return one vector for each passage."""
    prefixed_texts = [f"search_document: {text}" for text in passage_texts]
    return ollama.embed(model=EMBEDDING_MODEL, input=prefixed_texts).embeddings


def embed_question(question_text):
    """Return the vector for one question."""
    prefixed_text = f"search_query: {question_text}"
    return ollama.embed(model=EMBEDDING_MODEL, input=prefixed_text).embeddings[0]

QUESTION_INSTRUCTION = "Instruct: Retrieve text based on user query.\nQuery: "

@cache
def load_sentence_transformer(model_name):
    """Load a Hugging Face model once, then reuse it."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)

def embed_question_with(model_name, question_text):
    """Embed a question with the same model that embedded the passages."""
    if model_name == EMBEDDING_MODEL:
        return embed_question(question_text)
    model = load_sentence_transformer(model_name)
    vector = model.encode(QUESTION_INSTRUCTION + question_text, normalize_embeddings=True)
    return vector.tolist()
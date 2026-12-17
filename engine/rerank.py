"""Re-sort search results by how well each one answers the question."""

from functools import cache

from fastembed.rerank.cross_encoder import TextCrossEncoder

RERANKING_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"


@cache
def load_model():
    """Load the model once, then reuse it."""
    return TextCrossEncoder(RERANKING_MODEL)


def rerank(question_text, results):
    """Return the same results, best answer first."""
    passage_texts = [result["text"] for result in results]
    scores = load_model().rerank(question_text, passage_texts)
    for result, score in zip(results, scores):
        result["rerank_score"] = score
    return sorted(results, key=lambda result: result["rerank_score"], reverse=True)

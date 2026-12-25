"""Score the search against questions with known correct documents.

Run with: python -m evaluation.measure {library}
"""

import importlib
import sys

from engine.embed import EMBEDDING_MODEL
from engine.search import search, search_keywords, hybrid_search
from engine.rerank import rerank


PASSAGES_TO_FETCH = 200
PASSAGES_TO_RERANK = 50
CUTOFFS = [1, 5, 10, 25]


def rank_documents(results):
    """Return each citation once, in the order it first appears."""
    return list(dict.fromkeys(result["citation"] for result in results))

def rank_documents_by_all_passages(results, passages_counted=3):
    """Rank each case by its best few passages together, not just its best one.

    Each passage adds 1 divided by its place in the results, so a case with
    several good passages can overtake a case with one lucky passage.
    """
    case_scores = {}
    passages_seen = {}
    for place, result in enumerate(results, start=1):
        citation = result["citation"]
        if passages_seen.get(citation, 0) < passages_counted:
            case_scores[citation] = case_scores.get(citation, 0) + 1 / place
            passages_seen[citation] = passages_seen.get(citation, 0) + 1
    return sorted(case_scores, key=case_scores.get, reverse=True)

def recall_at(cutoff, ranked_citations, correct_citations):
    """Return the share of correct documents found in the top results."""
    found = correct_citations & set(ranked_citations[:cutoff])
    return len(found) / len(correct_citations)

def hit_at(cutoff, ranked_citations, correct_citations):
    """Return True if any correct document is in the top results."""
    return bool(correct_citations & set(ranked_citations[:cutoff]))

def reciprocal_rank(ranked_citations, correct_citations):
    """Return 1 divided by the place of the first correct document."""
    for place, citation in enumerate(ranked_citations, start=1):
        if citation in correct_citations:
            return 1 / place
    return 0

def measure(library_name, use_reranker, model_name, passages_per_case=None, use_keywords=False, use_hybrid=False):
    """Print the average scores over every question."""
    questions = list(
        importlib.import_module(f"libraries.{library_name}.questions").read_questions()
    )
    recall_totals = dict.fromkeys(CUTOFFS, 0)
    hit_totals = dict.fromkeys(CUTOFFS, 0)
    reciprocal_rank_total = 0

    for number, question in enumerate(questions, start=1):
        if use_keywords:
            results = search_keywords(question["question"], library_name, PASSAGES_TO_FETCH)
        elif use_hybrid:
            results = hybrid_search(question["question"], library_name, PASSAGES_TO_FETCH, model_name)
        else:
            results = search(question["question"], library_name, PASSAGES_TO_FETCH, model_name)
        if use_reranker:
            best_results = rerank(question["question"], results[:PASSAGES_TO_RERANK])
            results = best_results + results[PASSAGES_TO_RERANK:]
        if passages_per_case:
            ranked_citations = rank_documents_by_all_passages(results, passages_per_case)
        else:
            ranked_citations = rank_documents(results)
        correct_citations = question["correct_citations"]

        for cutoff in CUTOFFS:
            recall_totals[cutoff] += recall_at(
                cutoff, ranked_citations, correct_citations
            )
            hit_totals[cutoff] += hit_at(cutoff, ranked_citations, correct_citations)
        reciprocal_rank_total += reciprocal_rank(ranked_citations, correct_citations)

        if number % 50 == 0:
            print(f"{number} of {len(questions)} questions", flush=True)

    print()
    for cutoff in CUTOFFS:
        print(
            f"Top {cutoff}:  hit {hit_totals[cutoff] / len(questions):.3f}"
            f"  recall {recall_totals[cutoff] / len(questions):.3f}"
        )
    print(f"MRR: {reciprocal_rank_total / len(questions):.3f}")

if __name__ == "__main__":
    case_arguments = [argument for argument in sys.argv[2:] if argument.startswith("cases=")]
    passages_per_case = int(case_arguments[0].split("=")[1]) if case_arguments else None
    model_arguments = [
        argument for argument in sys.argv[2:]
        if argument not in ("rerank", "keywords", "hybrid") and not argument.startswith("cases=")
    ]
    model_name = model_arguments[0] if model_arguments else EMBEDDING_MODEL
    measure(
        sys.argv[1],
        use_reranker="rerank" in sys.argv,
        model_name=model_name,
        passages_per_case=passages_per_case,
        use_keywords="keywords" in sys.argv,
        use_hybrid="hybrid" in sys.argv,
    )
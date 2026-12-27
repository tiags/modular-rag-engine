"""Answer a question from a library, citing the passages used."""

from engine.search import hybrid_search, rank_documents_by_all_passages

PASSAGES_TO_SEARCH = 200
PASSAGES_COUNTED_PER_CASE = 5


def find_sources(question_text, library_name, model_name, number_of_cases=5, passages_shown_per_case=2):
    """Return the best cases for a question, each with its best passages."""
    results = hybrid_search(question_text, library_name, PASSAGES_TO_SEARCH, model_name)
    ranked_citations = rank_documents_by_all_passages(results, PASSAGES_COUNTED_PER_CASE)

    sources = []
    for citation in ranked_citations[:number_of_cases]:
        case_passages = [result for result in results if result["citation"] == citation]
        sources.extend(case_passages[:passages_shown_per_case])
    return sources
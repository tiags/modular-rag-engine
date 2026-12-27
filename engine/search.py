"""Find the passages by meaning or by keywords, closest to query.

Run with: python -m engine.search law "Your question here"
"""

import sys
import tomllib

from psycopg.rows import dict_row

from engine.database import connect
from engine.embed import EMBEDDING_MODEL, embed_question_with

RRF_CONSTANT = 60

FIND_CLOSEST_PASSAGES = """
    SELECT
        passages.id AS passage_id,
        documents.citation,
        documents.title,
        passages.paragraph_number,
        passages.last_paragraph_number,
        passages.text,
        1 - (embeddings.embedding <=> %(question_vector)s::vector) AS similarity
    FROM embeddings
    JOIN passages ON passages.id = embeddings.passage_id
    JOIN documents ON documents.id = passages.document_id
    WHERE documents.library = %(library)s AND embeddings.model = %(model)s
    ORDER BY embeddings.embedding <=> %(question_vector)s::vector
    LIMIT %(number_of_results)s
"""


def search(question_text, library_name, number_of_results, model_name=EMBEDDING_MODEL):
    """Return the closest passages, best match first."""
    question_vector = str(embed_question_with(model_name, question_text))
    with connect() as connection, connection.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            FIND_CLOSEST_PASSAGES,
            {
                "question_vector": question_vector,
                "library": library_name,
                "model": model_name,
                "number_of_results": number_of_results,
            },
        )
        return cursor.fetchall()


FIND_KEYWORD_PASSAGES = """
    WITH keyword_query AS (
        SELECT replace(
            plainto_tsquery('english', %(question_text)s)::text, ' & ', ' | '
        )::tsquery AS query
    )
    SELECT
        passages.id AS passage_id,
        documents.citation,
        documents.title,
        passages.paragraph_number,
        passages.text,
        ts_rank(passages.search_words, keyword_query.query) AS keyword_score
    FROM passages
    JOIN documents ON documents.id = passages.document_id
    CROSS JOIN keyword_query
    WHERE documents.library = %(library)s
      AND passages.search_words @@ keyword_query.query
    ORDER BY keyword_score DESC
    LIMIT %(number_of_results)s
"""


def search_keywords(question_text, library_name, number_of_results):
    """Return the passages sharing the most words with the question, best first."""
    with connect() as connection, connection.cursor(row_factory=dict_row) as cursor:
        cursor.execute(
            FIND_KEYWORD_PASSAGES,
            {
                "question_text": question_text,
                "library": library_name,
                "number_of_results": number_of_results,
            },
        )
        return cursor.fetchall()
    
    
def merge_with_rrf(result_lists, list_weights, rrf_constant=RRF_CONSTANT):
    """Merge ranked passage lists into one.

    Each passage scores 1 / (rrf_constant + place) in every list it appears
    in, and its scores are added up. Only places count, never raw scores.
    """
    rrf_scores = {}
    passages_by_id = {}
    for results, list_weight in zip(result_lists, list_weights):
        for place, result in enumerate(results, start=1):
            passage_id = result["passage_id"]
            rrf_scores[passage_id] = (
                rrf_scores.get(passage_id, 0) + list_weight / (rrf_constant + place)
            )
            passages_by_id.setdefault(passage_id, result)
    ranked_passage_ids = sorted(rrf_scores, key=rrf_scores.get, reverse=True)
    return [passages_by_id[passage_id] for passage_id in ranked_passage_ids]


def hybrid_search(question_text, library_name, number_of_results, model_name=EMBEDDING_MODEL):
    """Search by meaning and by keywords, then merge the two lists with RRF."""
    meaning_results = search(question_text, library_name, number_of_results, model_name)
    keyword_results = search_keywords(question_text, library_name, number_of_results)
    merged_results = merge_with_rrf([meaning_results, keyword_results], [0.7, 0.3])
    return merged_results[:number_of_results]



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

if __name__ == "__main__":
    library_name, question_text = sys.argv[1], sys.argv[2]
    with open(f"libraries/{library_name}/settings.toml", "rb") as settings_file:
        number_of_results = tomllib.load(settings_file)["search"]["number_of_results"]

    for result in search(question_text, library_name, number_of_results):
        source = result["citation"]
        if result["paragraph_number"]:
            source += f" at para {result['paragraph_number']}"
        print(f"\n{result['similarity']:.2f}  {source}  ({result['title']})")
        print(result["text"][:400])

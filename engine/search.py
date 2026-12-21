"""Find the passages closest in meaning to a question.

Run with: python -m engine.search law "Your question here"
"""

import sys
import tomllib

from psycopg.rows import dict_row

from engine.database import connect
from engine.embed import EMBEDDING_MODEL, embed_question_with

FIND_CLOSEST_PASSAGES = """
    SELECT
        documents.citation,
        documents.title,
        passages.paragraph_number,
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

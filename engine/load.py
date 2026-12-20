"""Split a library's documents and save them in Postgres."""

import importlib
import sys
import tomllib

from psycopg.types.json import Jsonb

from engine.database import connect
from engine.split import split_document

INSERT_DOCUMENT = """
    INSERT INTO documents (library, citation, title, year, url, licence, details)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    RETURNING id
"""

INSERT_PASSAGE = """
    INSERT INTO passages (document_id, position, paragraph_number, last_paragraph_number, text)
    VALUES (%s, %s, %s, %s, %s)
"""


def load_library(library_name):
    """Replace everything stored for one library."""
    with open(f"libraries/{library_name}/settings.toml", "rb") as settings_file:
        passage_settings = tomllib.load(settings_file)["passages"]
    library = importlib.import_module(f"libraries.{library_name}.documents")

    document_count = 0
    passage_count = 0
    with connect() as connection, connection.cursor() as cursor:
        cursor.execute("DELETE FROM documents WHERE library = %s", (library_name,))

        for document in library.read_documents():
            cursor.execute(
                INSERT_DOCUMENT,
                (
                    library_name,
                    document["citation"],
                    document["title"],
                    document["year"],
                    document["url"],
                    document["licence"],
                    Jsonb(document["details"]),
                ),
            )
            document_id = cursor.fetchone()[0]

            document_text = document["text"].replace("\x00", "")
            passages = split_document(document_text, passage_settings)
            cursor.executemany(
                INSERT_PASSAGE,
                [
                    (
                        document_id,
                        position,
                        passage["number"],
                        passage.get("last_number", passage["number"]),
                        passage["text"],
                    )
                    for position, passage in enumerate(passages)
                ],
            )
            document_count += 1
            passage_count += len(passages)

    print(f"Loaded {document_count} documents and {passage_count} passages")


if __name__ == "__main__":
    load_library(sys.argv[1])

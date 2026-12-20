"""Save a library's passages to a Parquet file, to embed somewhere else.

Run with: python -m engine.export_passages law
"""

import sys

import pandas

from engine.database import connect

SELECT_PASSAGES = """
    SELECT passages.id AS passage_id, passages.text
    FROM passages
    JOIN documents ON documents.id = passages.document_id
    WHERE documents.library = %s
    ORDER BY passages.id
"""


def export_passages(library_name):
    """Write data/<library>/passages_to_embed.parquet."""
    with connect() as connection, connection.cursor() as cursor:
        cursor.execute(SELECT_PASSAGES, (library_name,))
        rows = cursor.fetchall()

    output_file = f"data/{library_name}/passages_to_embed.parquet"
    pandas.DataFrame(rows, columns=["passage_id", "text"]).to_parquet(output_file)
    print(f"Saved {len(rows)} passages to {output_file}")


if __name__ == "__main__":
    export_passages(sys.argv[1])

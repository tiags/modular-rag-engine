"""Load vectors made elsewhere into the embeddings table.

Run with: python -m engine.import_vectors data/law/litil_vectors.parquet
Safe to run twice: vectors already stored are skipped.
"""

import sys

import pandas

from engine.database import connect

BATCH_SIZE = 1000

INSERT_VECTOR = """
    INSERT INTO embeddings (passage_id, model, embedding)
    VALUES (%s, %s, %s::vector)
    ON CONFLICT (passage_id, model) DO NOTHING
"""


def import_vectors(vector_file):
    """Insert every row of the file, committing in batches."""
    vectors = pandas.read_parquet(vector_file)
    rows = [
        (int(passage_id), model, str(embedding.tolist()))
        for passage_id, model, embedding in zip(
            vectors["passage_id"], vectors["model"], vectors["embedding"]
        )
    ]

    with connect() as connection, connection.cursor() as cursor:
        for position in range(0, len(rows), BATCH_SIZE):
            cursor.executemany(INSERT_VECTOR, rows[position:position + BATCH_SIZE])
            connection.commit()

    print(f"Imported {len(rows)} vectors for {vectors['model'].iloc[0]}")


if __name__ == "__main__":
    import_vectors(sys.argv[1])

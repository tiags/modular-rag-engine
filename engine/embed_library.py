"""Add a vector to every stored passage that does not have one yet.

Run with: python -m engine.embed_library law
Safe to stop and restart: finished batches are kept.
"""

import sys
import time

from engine.database import connect
from engine.embed import EMBEDDING_MODEL, embed_passages

BATCH_SIZE = 50

FIND_PASSAGES_WITHOUT_VECTORS = """
    SELECT passages.id, passages.text
    FROM passages
    JOIN documents ON documents.id = passages.document_id
    LEFT JOIN embeddings
        ON embeddings.passage_id = passages.id AND embeddings.model = %s
    WHERE documents.library = %s AND embeddings.passage_id IS NULL
    ORDER BY passages.id
"""

INSERT_VECTOR = """
    INSERT INTO embeddings (passage_id, model, embedding)
    VALUES (%s, %s, %s::vector)
"""


def embed_library(library_name):
    """Embed the remaining passages, saving after every batch."""
    with connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            FIND_PASSAGES_WITHOUT_VECTORS, (EMBEDDING_MODEL, library_name)
        )
        remaining_passages = cursor.fetchall()
        total = len(remaining_passages)
        print(f"{total} passages to embed with {EMBEDDING_MODEL}", flush=True)

        start_time = time.time()
        for position in range(0, total, BATCH_SIZE):
            batch = remaining_passages[position:position + BATCH_SIZE]
            vectors = embed_passages([text for _, text in batch])
            cursor.executemany(
                INSERT_VECTOR,
                [
                    (passage_id, EMBEDDING_MODEL, str(vector))
                    for (passage_id, _), vector in zip(batch, vectors)
                ],
            )
            connection.commit()

            finished = position + len(batch)
            if finished % 1000 == 0 or finished == total:
                seconds_per_passage = (time.time() - start_time) / finished
                hours_left = (total - finished) * seconds_per_passage / 3600
                print(f"{finished} of {total}, {hours_left:.1f} hours left", flush=True)


if __name__ == "__main__":
    embed_library(sys.argv[1])

"""Print a document's passages in order, to see where the cuts fall.

Run with: python -m evaluation.show_passages "2024 FC 2038" 6
Leave out the citation to pick a random document.
"""

import sys

from engine.database import connect

citation = sys.argv[1] if len(sys.argv) > 1 else None
passages_to_show = int(sys.argv[2]) if len(sys.argv) > 2 else 6

with connect() as connection, connection.cursor() as cursor:
    if citation is None:
        cursor.execute(
            "SELECT citation FROM documents WHERE library = 'law' ORDER BY random() LIMIT 1"
        )
        citation = cursor.fetchone()[0]
    cursor.execute(
        """
        SELECT passages.paragraph_number, passages.last_paragraph_number, passages.text
        FROM passages
        JOIN documents ON documents.id = passages.document_id
        WHERE documents.citation = %s
        ORDER BY passages.position
        LIMIT %s
        """,
        (citation, passages_to_show),
    )
    rows = cursor.fetchall()

print(f"=== {citation}: first {len(rows)} passages ===")
for first_number, last_number, text in rows:
    print(f"\n----- paras {first_number} to {last_number}, {len(text)} characters -----")
    print(text)

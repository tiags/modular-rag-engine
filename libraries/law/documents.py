
"""Hand the engine the law documents in its standard shape."""

import pandas

DOCUMENTS_FILE = "data/law/documents.parquet"


def read_documents():
    """Yield one dictionary per document."""
    table = pandas.read_parquet(DOCUMENTS_FILE)
    table = table.astype(object).where(table.notna(), None)

    for row in table.to_dict("records"):
        yield {
            "citation": row["citation"],
            "title": row["name"],
            "year": row["year"],
            "url": row["url"],
            "licence": row["upstream_license"],
            "details": {"court": row["original_source"]},
            "text": row["text"] or "",
        }

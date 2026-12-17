"""Hand the evaluation the law questions in its standard shape."""

import pandas

QUESTIONS_FILE = "data/law/queries.parquet"


def read_questions():
    """Yield one dictionary per question."""
    table = pandas.read_parquet(QUESTIONS_FILE)
    for row in table.to_dict("records"):
        yield {
            "question": row["query_text"],
            "correct_citations": set(row["ground_truth_citations"]),
        }

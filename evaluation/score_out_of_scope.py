"""Measure how closely out-of-scope questions match the library.

Run with: python -m evaluation.score_out_of_scope [library name]
"""

import sys
import tomllib

from engine.answer import find_sources

library_name = sys.argv[1]
with open(f"libraries/{library_name}/settings.toml", "rb") as settings_file:
    model_name = tomllib.load(settings_file)["search"]["embedding_model"]
with open(f"libraries/{library_name}/out_of_scope.txt") as questions_file:
    questions = [line.strip() for line in questions_file if line.strip()]

question_scores = []
for question_text in questions:
    sources, best_similarity = find_sources(question_text, library_name, model_name)
    question_scores.append((best_similarity, question_text))

for best_similarity, question_text in sorted(question_scores):
    print(f"{best_similarity:.3f}  {question_text}")
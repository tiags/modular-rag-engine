"""Check whether search similarity predicts finding a correct case.

Run with: python -m evaluation.calibrate_similarity law
"""

import importlib
import sys
import tomllib

from engine.search import hybrid_search, rank_documents_by_all_passages

PASSAGES_TO_SEARCH = 200
PASSAGES_COUNTED_PER_CASE = 5
NUMBER_OF_GROUPS = 5

library_name = sys.argv[1]
with open(f"libraries/{library_name}/settings.toml", "rb") as settings_file:
    model_name = tomllib.load(settings_file)["search"]["embedding_model"]
questions = list(
    importlib.import_module(f"libraries.{library_name}.questions").read_questions()
)

question_results = []
for number, question in enumerate(questions, start=1):
    results = hybrid_search(question["question"], library_name, PASSAGES_TO_SEARCH, model_name)
    similarities = [result["similarity"] for result in results if result.get("similarity") is not None]
    ranked_citations = rank_documents_by_all_passages(results, PASSAGES_COUNTED_PER_CASE)
    found_in_top_five = bool(question["correct_citations"] & set(ranked_citations[:5]))
    question_results.append((max(similarities), found_in_top_five))
    if number % 50 == 0:
        print(f"{number} of {len(questions)} questions")

question_results.sort()
group_size = len(question_results) // NUMBER_OF_GROUPS
print("\nBest similarity      Correct case in top 5")
for group_number in range(NUMBER_OF_GROUPS):
    start = group_number * group_size
    end = len(question_results) if group_number == NUMBER_OF_GROUPS - 1 else start + group_size
    group = question_results[start:end]
    hit_rate = sum(found for _, found in group) / len(group)
    print(f"{group[0][0]:.3f} to {group[-1][0]:.3f}     {hit_rate:.1%}")
    
print()
for threshold in (0.45, 0.48, 0.50, 0.52):
    questions_below = sum(similarity < threshold for similarity, _ in question_results)
    print(f"Below {threshold:.2f}: {questions_below} of {len(question_results)} benchmark questions")
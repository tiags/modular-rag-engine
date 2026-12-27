"""Count documents whose lines are hard-wrapped (broken mid-sentence).

Run with: python -m evaluation.count_wrapped
"""

from libraries.law.documents import read_documents


def is_hard_wrapped(document_text):
    long_lines = [line.strip() for line in document_text.splitlines() if len(line.strip()) > 40]
    if not long_lines:
        return False
    lines_ending_mid_sentence = [
        line for line in long_lines if line[-1].isalpha() or line[-1] == ","
    ]
    return len(lines_ending_mid_sentence) / len(long_lines) > 0.5


all_documents = list(read_documents())
wrapped_documents = [
    document for document in all_documents if is_hard_wrapped(document["text"])
]
wrapped_with_paragraph_numbers = [
    document["citation"] for document in wrapped_documents if "[1]" in document["text"]
]
print(f"{len(wrapped_documents)} of {len(all_documents)} documents look hard-wrapped")
print(f"{len(wrapped_with_paragraph_numbers)} of those have numbered paragraphs")
print(wrapped_with_paragraph_numbers[:10])
print("2013 FC 196 caught:", "2013 FC 196" in wrapped_with_paragraph_numbers)
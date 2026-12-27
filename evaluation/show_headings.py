"""Print lines that look like headings, to test the shape rule.

Run with: python -m evaluation.show_headings 3
"""

import random
import sys

from libraries.law.documents import read_documents

def is_heading_shaped(line):
    return (
        0 < len(line) <= 120
        and not line.startswith("[")
        and not line.endswith((".", ";", ",", ":"))
    )
    
def is_hard_wrapped(document_text):
    long_lines = [line.strip() for line in document_text.splitlines() if len(line.strip()) > 40]
    if not long_lines:
        return False
    lines_ending_mid_sentence = [
        line for line in long_lines if line[-1].isalpha() or line[-1] == ","
    ]
    return len(lines_ending_mid_sentence) / len(long_lines) > 0.5

documents_to_show = int(sys.argv[1]) if len(sys.argv) > 1 else 3
all_documents = list(read_documents())
if "wrapped" in sys.argv:
    all_documents = [
        document for document in all_documents if is_hard_wrapped(document["text"])
    ]


for document in random.sample(all_documents, documents_to_show):
    print(f"\n=== {document['citation']} ===")
    text_from_first_paragraph = document["text"][document["text"].find("[1]"):]
    lines = [line.strip() for line in text_from_first_paragraph.splitlines() if line.strip()]
    for line_number, line in enumerate(lines):
        if not is_heading_shaped(line):
            continue
        for following_line in lines[line_number + 1 : line_number + 4]:
            if following_line.startswith("["):
                print("   ", line)
                break
            if not is_heading_shaped(following_line):
                break
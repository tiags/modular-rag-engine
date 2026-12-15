"""Split a document into passages."""

import re

def split_into_numbered_paragraphs(document_text, paragraph_marker):
    """Return each numbered paragraph with its number and text.
    paragraph_marker is a pattern from the library's settings. Its one
    group captures the paragraph number.
    """
    start_positions = []
    for marker in re.finditer(paragraph_marker, document_text, re.MULTILINE):
        expected_number = len(start_positions) + 1
        if int(marker.group(1)) == expected_number:
            start_positions.append(marker.start())

    end_positions = start_positions[1:] + [len(document_text)]

    paragraphs = []
    for paragraph_number, (start, end) in enumerate(
        zip(start_positions, end_positions), start=1
    ):
        paragraphs.append(
            {"number": paragraph_number, "text": document_text[start:end].strip()}
        )
    return paragraphs

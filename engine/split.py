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


def split_by_length(text, maximum_characters, overlap_characters):
    """Return overlapping passages that end on a full sentence if possible."""
    if overlap_characters * 2 >= maximum_characters:
        raise ValueError("The overlap must be under half the maximum length.")

    text = text.strip()
    passages = []
    start = 0
    while start < len(text):
        end = min(start + maximum_characters, len(text))
        if end < len(text):
            for boundary in (". ", "\n", " "):
                boundary_position = text.rfind(boundary, start, end)
                if boundary_position > start + maximum_characters // 2:
                    end = boundary_position + len(boundary)
                    break

        passages.append(text[start:end].strip())

        if end == len(text):
            break
        start = end - overlap_characters
        next_space = text.find(" ", start, end)
        if next_space != -1:
            start = next_space + 1
    return passages

def split_document(document_text, passage_settings):
    """Return passages, each with its text and paragraph number, if any."""
    paragraphs = []
    paragraph_marker = passage_settings.get("paragraph_marker")
    if paragraph_marker:
        paragraphs = split_into_numbered_paragraphs(document_text, paragraph_marker)
    if not paragraphs:
        paragraphs = [{"number": None, "text": document_text}]

    section_heading = passage_settings.get("section_heading")
    if section_heading:
        paragraphs = move_headings_forward(paragraphs, section_heading)

    passages = []
    for paragraph in paragraphs:
        pieces = split_by_length(
            paragraph["text"],
            passage_settings["maximum_characters"],
            passage_settings["overlap_characters"],
        )
        for piece_number, passage_text in enumerate(pieces):
            passages.append({
                "number": paragraph["number"],
                "text": passage_text,
                "starts_section": paragraph.get("starts_section") and piece_number == 0,
            })

    if passage_settings.get("group_paragraphs"):
        return group_neighbours(passages, passage_settings["maximum_characters"])
    return passages

def move_headings_forward(paragraphs, section_heading):
    """Move each heading to the start of the paragraph it introduces.

    A heading sits between two numbered paragraphs, so the splitter leaves it
    at the end of the earlier one. This moves it to the next paragraph and
    marks that paragraph as the start of a new section.
    """
    heading_pattern = re.compile(section_heading, re.IGNORECASE | re.MULTILINE)
    carried_heading = None
    for paragraph in paragraphs:
        heading = heading_pattern.search(paragraph["text"])
        next_heading = None
        if heading:
            next_heading = paragraph["text"][heading.start():].strip()
            paragraph["text"] = paragraph["text"][:heading.start()].strip()

        paragraph["starts_section"] = carried_heading is not None
        if carried_heading:
            paragraph["text"] = carried_heading + "\n\n" + paragraph["text"]
        carried_heading = next_heading

    if carried_heading:
        paragraphs[-1]["text"] += "\n\n" + carried_heading
    return paragraphs


def group_neighbours(passages, maximum_characters):
    """Join neighbouring paragraphs while they fit, never across a section."""
    groups = []
    for passage in passages:
        if groups and not passage.get("starts_section"):
            current = groups[-1]
            joined_text = current["text"] + "\n\n" + passage["text"]
            is_new_paragraph = passage["number"] != current["last_number"]
            if is_new_paragraph and len(joined_text) <= maximum_characters:
                current["text"] = joined_text
                current["last_number"] = passage["number"]
                continue
        groups.append({**passage, "last_number": passage["number"]})
    return groups
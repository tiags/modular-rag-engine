"""Check an answer's quotes and citations against the sources it was given."""

import re

QUOTE_WITH_CITATION = re.compile(r'[“"]([^”"]+)[”"]\s*\(((?:[^()]|\([^()]*\))+)\)')
MAXIMUM_GAP_BETWEEN_QUOTE_PIECES = 300

def find_quoted_citations(answer_text):
    """Return each quote in the answer with the citation written after it."""
    return [
        {"quote": match.group(1), "citation_text": match.group(2)}
        for match in QUOTE_WITH_CITATION.finditer(answer_text)
    ]
    
def normalize(text):
    """Lower-case the text, drop quote marks and apostrophes, collapse spaces."""
    text = re.sub(r"[\"'‘’“”\[\]]", "", text)
    return " ".join(text.lower().split())


def find_cited_sources(citation_text, sources):
    """Return the sources whose citation the citation text starts with."""
    matching_sources = [source for source in sources if citation_text.startswith(source["citation"])]
    longest_citation = max((len(source["citation"]) for source in matching_sources), default=0)
    return [source for source in matching_sources if len(source["citation"]) == longest_citation]


def pieces_appear_in_order_close_together(quote_pieces, case_text):
    """True if, from some starting point, each piece follows the last with only a short gap."""
    first_piece_position = case_text.find(quote_pieces[0])
    while first_piece_position != -1:
        if chain_continues(quote_pieces[1:], case_text, first_piece_position + len(quote_pieces[0])):
            return True
        first_piece_position = case_text.find(quote_pieces[0], first_piece_position + 1)
    return False


def chain_continues(remaining_pieces, case_text, previous_piece_end):
    """True if the remaining pieces each follow the last within the allowed gap."""
    for piece in remaining_pieces:
        piece_position = case_text.find(piece, previous_piece_end)
        if piece_position == -1 or piece_position - previous_piece_end > MAXIMUM_GAP_BETWEEN_QUOTE_PIECES:
            return False
        previous_piece_end = piece_position + len(piece)
    return True


def check_quote(found, sources):
    """Return a short verdict on one quote and its citation."""
    cited_sources = find_cited_sources(found["citation_text"], sources)
    if not cited_sources:
        return "citation not in sources"

    case_text = normalize(" ".join(source["text"] for source in cited_sources))
    quote_pieces = [piece for piece in re.split(r"\.\.\.|…|\[[^\]]*\]", found["quote"]) if piece.strip()]
    normalized_pieces = [normalize(piece) for piece in quote_pieces]
    if not pieces_appear_in_order_close_together(normalized_pieces, case_text):
        return "quote not found in source"

    paragraph_match = re.search(r"paras?\s+(\d+)", found["citation_text"])
    if paragraph_match:
        cited_paragraph = int(paragraph_match.group(1))
        paragraph_in_range = any(
            source["paragraph_number"] is not None
            and source["paragraph_number"]
            <= cited_paragraph
            <= (source["last_paragraph_number"] or source["paragraph_number"])
            for source in cited_sources
        )
        if not paragraph_in_range:
            return "paragraph outside the source"
    return "verified"


def check_answer(answer_text, sources):
    """Check every quote in an answer against the sources."""
    return [
        {**found, "result": check_quote(found, sources)}
        for found in find_quoted_citations(answer_text)
    ]
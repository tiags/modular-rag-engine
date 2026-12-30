"""Check an answer's quotes and citations against the sources it was given."""

import re

QUOTE_WITH_CITATION = re.compile(r'[“"]([^”"]+)[”"]\s*\(([^)]+)\)')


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


def check_quote(found, sources):
    """Return a short verdict on one quote and its citation."""
    cited_sources = find_cited_sources(found["citation_text"], sources)
    if not cited_sources:
        return "citation not in sources"

    case_text = normalize(" ".join(source["text"] for source in cited_sources))
    quote_pieces = [piece for piece in re.split(r"\.\.\.|…|\[[^\]]*\]", found["quote"]) if piece.strip()]
    if not all(normalize(piece) in case_text for piece in quote_pieces):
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
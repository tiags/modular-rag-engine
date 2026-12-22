from engine.split import split_by_length, split_document, split_into_numbered_paragraphs

SAMPLE_TEXT = "This is a sentence about nothing. " * 300


def test_split_by_length_stops_at_the_end():
    passages = split_by_length(SAMPLE_TEXT, 2000, 400)
    assert len(passages) == 7
    assert passages[-1].endswith("nothing.")


def test_split_by_length_respects_the_maximum():
    passages = split_by_length(SAMPLE_TEXT, 2000, 400)
    assert all(len(passage) <= 2000 for passage in passages)


def test_quoted_paragraph_numbers_are_ignored():
    document_text = "[1] First.\n\n[40] Quoted.\n\n[2] Second."
    paragraphs = split_into_numbered_paragraphs(document_text, r"^\[(\d+)\]")
    assert [paragraph["number"] for paragraph in paragraphs] == [1, 2]


def test_words_are_never_cut_in_half():
    text_without_full_stops = "employment insurance benefits; " * 300
    allowed_words = {"employment", "insurance", "benefits;"}
    for passage in split_by_length(text_without_full_stops, 2000, 400):
        assert set(passage.split()) <= allowed_words

SECTION_SETTINGS = {
    "paragraph_marker": r"^\[(\d+)\]",
        "main_heading": r"^(?:[IVX]+\.\s|(?:Overview|Introduction|Background|Facts|Issues?|Analysis|Discussion|Standard of Review|Conclusion|Disposition|Decision|Reasons|Judgment)$)",
    "maximum_characters": 2000,
    "overlap_characters": 400,
    "group_paragraphs": True,
}

SECTIONED_DECISION = """Contents
I. Overview
II. Analysis

[1] The applicant appeals.

II. Analysis

[2] The first issue is delay.

[3] The second issue is cost.

III. Disposition

[4] The appeal is dismissed.
"""


def test_groups_never_cross_a_heading():
    passages = split_document(SECTIONED_DECISION, SECTION_SETTINGS)
    paragraph_ranges = [(passage["number"], passage["last_number"]) for passage in passages]
    assert paragraph_ranges == [(1, 1), (2, 3), (4, 4)]


def test_headings_move_to_the_section_they_introduce():
    passages = split_document(SECTIONED_DECISION, SECTION_SETTINGS)
    assert passages[0]["text"] == "[1] The applicant appeals."
    assert passages[1]["text"].startswith("II. Analysis")
    assert passages[2]["text"].startswith("III. Disposition")
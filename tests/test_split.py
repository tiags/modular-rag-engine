from engine.split import split_by_length, split_into_numbered_paragraphs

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

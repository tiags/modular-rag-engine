from engine.check import check_answer, find_quoted_citations

SOURCES = [
    {
        "citation": "2021 SST 180",
        "paragraph_number": 18,
        "last_paragraph_number": 21,
        "text": (
            "[18] In most cases, claimants have an obligation to make efforts to seek\n"
            "alternative employment before making a unilateral decision to quit a job.\n\n"
            "[21] As the Commission argues, the Appellant could have waited until she\n"
            "had assurance of another job before leaving the one she had."
        ),
    },
    {
        "citation": "2023 ONSC 6964",
        "paragraph_number": 70,
        "last_paragraph_number": 72,
        "text": (
            "[72] However, as stated, the equalization and matrimonial home provisions\n"
            'of the FLA do not apply since the Applicant and Respondent were not "spouses"\n'
            "as defined by the FLA."
        ),
    },
]


def first_result(answer_text):
    return check_answer(answer_text, SOURCES)[0]["result"]


def test_finds_quote_and_citation():
    found = find_quoted_citations('"Quit a job" (2021 SST 180, para 18). Why it matters.')
    assert found == [{"quote": "Quit a job", "citation_text": "2021 SST 180, para 18"}]


def test_real_quote_is_verified():
    answer = '"The Appellant could have waited until she had assurance of another job" (2021 SST 180, para 21)'
    assert first_result(answer) == "verified"


def test_invented_quote_is_caught():
    answer = '"Claimants are always entitled to benefits" (2021 SST 180, para 19)'
    assert first_result(answer) == "quote not found in source"


def test_paragraph_outside_source_is_caught():
    answer = '"claimants have an obligation to make efforts" (2021 SST 180, para 40)'
    assert first_result(answer) == "paragraph outside the source"


def test_case_not_in_sources_is_caught():
    answer = '"claimants have an obligation" (2019 FC 137, para 28)'
    assert first_result(answer) == "citation not in sources"


def test_different_quote_marks_still_match():
    answer = (
        "\"were not 'spouses' as defined by the FLA\" (2023 ONSC 6964, para 72, Ontario)"
    )
    assert first_result(answer) == "verified"


def test_each_piece_around_an_ellipsis_is_checked():
    answer = '"In most cases... before making a unilateral decision" (2021 SST 180, para 18)'
    assert first_result(answer) == "verified"
    
def test_bracketed_change_in_source_still_matches():
    sources = [{"citation": "2024 FC 2038", "paragraph_number": 9, "last_paragraph_number": 9,
                "text": "“[t]he test for determining whether an individual had ‘just cause’”"}]
    answer = '"The test for determining whether an individual had just cause" (2024 FC 2038, para 9)'
    assert check_answer(answer, sources)[0]["result"] == "verified"


def test_bracketed_change_in_quote_is_a_gap():
    answer = '"[she] could have waited until she had assurance of another job" (2021 SST 180, para 21)'
    assert first_result(answer) == "verified"
    
def test_brackets_inside_a_citation_are_kept():
    found = find_quoted_citations('"a rule" (RSY 2002, c 83, s 22(2), Yukon). Why.')
    assert found[0]["citation_text"] == "RSY 2002, c 83, s 22(2), Yukon"
    
def test_pieces_stitched_from_far_apart_are_caught():
    sources = [{"citation": "2015 ONSC 1984", "paragraph_number": 3, "last_paragraph_number": 5,
                "text": "[3] Ms. Yonathan claims she contributed financially to the purchase. "
                        + "Other submissions follow. " * 20
                        + "[5] Therefore, there is no constructive trust resulting from an unjust enrichment."}]
    answer = '"she contributed financially to the purchase... there is no constructive trust" (2015 ONSC 1984, para 3)'
    assert check_answer(answer, sources)[0]["result"] == "quote not found in source"
    
def test_first_piece_appearing_earlier_does_not_break_the_chain():
    sources = [{"citation": "2023 SCC 3", "paragraph_number": 92, "last_paragraph_number": 97,
                "text": "[92] a firearm is an aggravating factor. " + "More reasons follow. " * 30
                        + "[97] As discussed above, firearm in this context encompasses ordinary hunting rifles."}]
    answer = '"Firearm... encompasses ordinary hunting rifles" (2023 SCC 3, para 97)'
    assert check_answer(answer, sources)[0]["result"] == "verified"
from engine.trust import trust_score

TRUST_SETTINGS = {
    "similarity_boundaries": [0.580, 0.621, 0.651, 0.684],
    "success_rates": [60, 71, 76, 81, 88],
    "source_labels": ["weak", "moderate", "moderate", "strong", "strong"],
    "failed_quote_cap": 40,
    "no_sources_threshold": 0.48,
    "no_sources_score": 20,
}
ALL_VERIFIED = [{"result": "verified"}] * 3
ONE_FAILED = [{"result": "verified"}, {"result": "quote not found in source"}]


def test_strong_sources_with_verified_quotes():
    assert trust_score(0.654, ALL_VERIFIED, TRUST_SETTINGS)["score"] == 81


def test_weak_sources_score_low():
    assert trust_score(0.562, ALL_VERIFIED, TRUST_SETTINGS)["source_label"] == "weak"


def test_a_failed_quote_caps_the_score():
    assert trust_score(0.700, ONE_FAILED, TRUST_SETTINGS)["score"] == 40


def test_no_quotes_caps_the_score():
    assert trust_score(0.700, [], TRUST_SETTINGS)["score"] == 40


def test_a_boundary_value_goes_to_the_group_above():
    assert trust_score(0.580, ALL_VERIFIED, TRUST_SETTINGS)["score"] == 71
    
def test_very_low_similarity_means_no_relevant_sources():
    result = trust_score(0.40, ALL_VERIFIED, TRUST_SETTINGS)
    assert result["score"] == 20 and result["source_label"] == "no relevant"
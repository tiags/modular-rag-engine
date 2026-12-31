"""Score how far an answer can be trusted, from measured signals only."""

from bisect import bisect_right


def trust_score(best_similarity, checks, trust_settings):
    """Return a 0-100 score, a label for the sources and the quote check counts."""
    source_group = bisect_right(trust_settings["similarity_boundaries"], best_similarity)
    score = trust_settings["success_rates"][source_group]
    source_label = trust_settings["source_labels"][source_group]

    verified_count = sum(check["result"] == "verified" for check in checks)
    all_quotes_verified = bool(checks) and verified_count == len(checks)
    if not all_quotes_verified:
        score = min(score, trust_settings["failed_quote_cap"])
    
    if best_similarity < trust_settings["no_sources_threshold"]:
        score = min(score, trust_settings["no_sources_score"])
        source_label = "no relevant"

    return {
        "score": score,
        "source_label": source_label,
        "verified_count": verified_count,
        "quote_count": len(checks),
    }
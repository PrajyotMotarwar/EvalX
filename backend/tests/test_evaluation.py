import pytest

from app.evaluation import normalized_exact_match, summarize_binary


def test_normalized_exact_match_uses_unicode_case_and_whitespace():
    assert normalized_exact_match("  ＣＡＮＢＥＲＲＡ\n", "Canberra")
    assert not normalized_exact_match("Canberra!", "Canberra")


def test_summary_is_seeded_and_rejects_invalid_data():
    scores = [True, False, True, False]
    summary = summarize_binary(scores, seed=7, samples=100)
    assert summary == summarize_binary(scores, seed=7, samples=100)
    assert summary["mean"] == 0.5
    assert summary["sample_count"] == 4
    with pytest.raises(ValueError):
        summarize_binary([], seed=7)
    with pytest.raises(ValueError):
        summarize_binary([1], seed=7)

import pytest

from app.analytics import rank_comparable


def test_ranking_uses_actual_counts_and_rejects_incompatible_runs():
    results = [
        {"model_id": "a", "configuration_fingerprint": "same", "correct": 1, "sample_count": 2},
        {"model_id": "b", "configuration_fingerprint": "same", "correct": 2, "sample_count": 2},
    ]
    assert [item["model_id"] for item in rank_comparable(results)] == ["b", "a"]
    results[1]["configuration_fingerprint"] = "different"
    with pytest.raises(ValueError):
        rank_comparable(results)


def test_ranking_rejects_empty_samples():
    with pytest.raises(ValueError):
        rank_comparable([{"model_id": "a", "configuration_fingerprint": "same", "correct": 0, "sample_count": 0}])

"""Comparisons of results produced by the same evaluation configuration."""


def rank_comparable(results: list[dict]) -> list[dict]:
    if not results:
        return []
    fingerprint = results[0].get("configuration_fingerprint")
    if not fingerprint or any(item.get("configuration_fingerprint") != fingerprint for item in results):
        raise ValueError("Results must share a configuration fingerprint")
    if any(type(item.get("correct")) is not int or type(item.get("sample_count")) is not int or item["sample_count"] <= 0 or not 0 <= item["correct"] <= item["sample_count"] for item in results):
        raise ValueError("Results must contain valid sample counts")
    scored = [{**item, "accuracy": item["correct"] / item["sample_count"]} for item in results]
    return sorted(scored, key=lambda item: (-item["accuracy"], item["model_id"]))

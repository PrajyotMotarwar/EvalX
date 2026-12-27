"""Scoring and reproducible summaries for reference-answer datasets."""

import math
import random
import statistics
import unicodedata


def normalized_exact_match(response: str, reference: str) -> bool:
    def normalize(value: str) -> str:
        return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

    return normalize(response) == normalize(reference)


def summarize_binary(values: list[bool], *, seed: int, samples: int = 2000) -> dict:
    if not values or not all(type(value) is bool for value in values):
        raise ValueError("At least one boolean score is required")
    if not 100 <= samples <= 100000:
        raise ValueError("Bootstrap samples must be between 100 and 100000")
    rng = random.Random(seed)
    count = len(values)
    means = sorted(sum(rng.choices(values, k=count)) / count for _ in range(samples))
    return {
        "sample_count": count,
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "standard_deviation": statistics.pstdev(values),
        "confidence_interval_95": [means[math.floor(0.025 * (samples - 1))], means[math.ceil(0.975 * (samples - 1))]],
        "bootstrap_seed": seed,
        "bootstrap_samples": samples,
    }

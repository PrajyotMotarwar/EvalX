"""Agreement metrics for comparing two binary evaluators."""
from typing import Sequence
from sklearn.metrics import cohen_kappa_score

def cohen_kappa(first: Sequence[bool], second: Sequence[bool]) -> float:
    """Return chance-corrected agreement, or 0 when inputs are unusable."""
    if len(first) != len(second) or not first:
        return 0.0
    return round(float(cohen_kappa_score(first, second)), 3)

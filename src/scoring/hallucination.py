"""Lightweight lexical grounding score; replaceable with a classifier."""
import re
def score(response: str, reference: str) -> dict:
    words = lambda s: set(re.findall(r"\b\w{3,}\b", s.lower()))
    expected, actual = words(reference), words(response)
    overlap = len(expected & actual) / max(1, len(expected))
    return {"hallucinated": overlap < .35, "confidence": round(1 - overlap, 3), "grounding_score": round(overlap, 3)}

def score_with_huggingface(response: str, reference: str, model_name: str = "vectara/hallucination_evaluation_model") -> dict:
    """Optional local classifier score. Downloads a model on first run.

    The Vectara model requires remote model code, so callers deliberately opt in
    by invoking this method instead of loading it during normal dashboard use.
    """
    from transformers import pipeline
    classifier = pipeline("text-classification", model=model_name, trust_remote_code=True)
    result = classifier(f"Reference: {reference}\nResponse: {response}", truncation=True)[0]
    label = str(result["label"]).lower()
    return {"hallucinated": "halluc" in label, "confidence": round(float(result["score"]), 3), "model": model_name}

import json, re
def score(response: str, requirements: dict) -> dict:
    checks = {}
    if "max_words" in requirements: checks["max_words"] = len(response.split()) <= requirements["max_words"]
    if requirements.get("required_keywords"): checks["keywords"] = all(x.lower() in response.lower() for x in requirements["required_keywords"])
    if requirements.get("json_output"):
        try: json.loads(response); checks["json"] = True
        except (ValueError, TypeError): checks["json"] = False
    if requirements.get("bullet_list"): checks["bullets"] = bool(re.search(r"(?m)^\s*[-*•] ", response))
    return {"instruction_pass": all(checks.values()) if checks else True, "checks": checks}

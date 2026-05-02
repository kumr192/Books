from app.pipeline.verify import _extract_json


def test_extracts_clean_json():
    raw = '{"consistency": 0.92, "missing_facts": [], "hallucinations": []}'
    out = _extract_json(raw)
    assert out["consistency"] == 0.92


def test_extracts_json_with_surrounding_prose():
    raw = 'Here is the result:\n{"consistency": 0.5, "missing_facts": ["x"], "hallucinations": []}\nThanks.'
    out = _extract_json(raw)
    assert out["consistency"] == 0.5
    assert out["missing_facts"] == ["x"]


def test_unparseable_returns_zero():
    out = _extract_json("nope")
    assert out["consistency"] == 0.0

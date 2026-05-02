import json
import re

from anthropic import Anthropic

from app.config import settings

JUDGE_PROMPT = (
    "You are a strict factual-consistency judge. Compare a SOURCE transcript against a "
    "SIMPLIFIED rewrite. Decide whether the simplification preserves the source facts and "
    "introduces no new claims.\n\n"
    "Respond with ONLY a JSON object, no prose, no markdown fences, in this exact shape:\n"
    '{"consistency": <float 0..1>, "missing_facts": [<string>...], "hallucinations": [<string>...]}'
)

_client: Anthropic | None = None


def _client_singleton() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _extract_json(text: str) -> dict:
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return {"consistency": 0.0, "missing_facts": [], "hallucinations": ["judge returned no JSON"]}
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return {"consistency": 0.0, "missing_facts": [], "hallucinations": ["judge JSON unparseable"]}


def verify(transcript: str, simplified: str) -> dict:
    client = _client_singleton()
    msg = client.messages.create(
        model=settings.haiku_model,
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": JUDGE_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": f"SOURCE:\n{transcript}\n\nSIMPLIFIED:\n{simplified}",
            }
        ],
    )
    raw = "".join(b.text for b in msg.content if b.type == "text")
    parsed = _extract_json(raw)
    parsed.setdefault("consistency", 0.0)
    parsed.setdefault("missing_facts", [])
    parsed.setdefault("hallucinations", [])
    try:
        parsed["consistency"] = float(parsed["consistency"])
    except (TypeError, ValueError):
        parsed["consistency"] = 0.0
    return parsed

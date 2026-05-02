from anthropic import Anthropic

from app.config import settings

SYSTEM_PROMPT = (
    "You rewrite transcripts so a 10-year-old can understand them.\n"
    "Rules:\n"
    "- Keep all facts accurate. Do not add information that isn't in the transcript.\n"
    "- Use short sentences and everyday words.\n"
    "- When jargon appears, replace it with a simple word or a brief analogy in parentheses.\n"
    "- Aim for a Flesch-Kincaid grade level of 6 or lower.\n"
    "Output format (Markdown):\n"
    "**What this is about:** <one sentence intro>\n\n"
    "**Key points:**\n"
    "- <bullet 1>\n- <bullet 2>\n- ... (3 to 7 bullets total)\n\n"
    "**Takeaway:** <one sentence>"
)

_client: Anthropic | None = None


def _client_singleton() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


def simplify(transcript: str, *, stricter: bool = False, prior_grade: float | None = None) -> str:
    client = _client_singleton()

    user_text = f"Transcript:\n\n{transcript}"
    if stricter and prior_grade is not None:
        user_text = (
            f"Your previous attempt scored Flesch-Kincaid grade {prior_grade:.1f}, "
            f"which is too high. Simplify further: shorter sentences, more common words.\n\n"
            + user_text
        )

    msg = client.messages.create(
        model=settings.haiku_model,
        max_tokens=2048,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": user_text}],
    )
    return "".join(b.text for b in msg.content if b.type == "text").strip()

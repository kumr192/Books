def render_text(payload: dict) -> str:
    return (
        f"ClearCast result: {payload['job_id']}\n"
        f"Audio: {payload['audio_seconds']:.1f}s | Processing: {payload['processing_seconds']:.1f}s "
        f"| FK grade: {payload['fk_grade']:.1f} | Consistency: {payload['consistency_score']:.2f}\n\n"
        "=== TRANSCRIPT ===\n"
        f"{payload['transcript']}\n\n"
        "=== SIMPLE EXPLANATION ===\n"
        f"{payload['simplified']}\n"
    )


def render_markdown(payload: dict) -> str:
    return (
        f"# ClearCast result\n\n"
        f"- **Audio length:** {payload['audio_seconds']:.1f}s\n"
        f"- **Processing time:** {payload['processing_seconds']:.1f}s\n"
        f"- **Reading grade (Flesch-Kincaid):** {payload['fk_grade']:.1f}\n"
        f"- **Factual consistency:** {payload['consistency_score']:.2f}\n\n"
        "## Transcript\n\n"
        f"{payload['transcript']}\n\n"
        "## Simple Explanation\n\n"
        f"{payload['simplified']}\n"
    )

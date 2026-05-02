import textstat


def flesch_kincaid_grade(text: str) -> float:
    if not text.strip():
        return 0.0
    return float(textstat.flesch_kincaid_grade(text))

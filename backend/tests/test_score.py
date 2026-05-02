from app.pipeline.score import flesch_kincaid_grade


def test_simple_text_low_grade():
    text = "The cat sat. The dog ran. They were happy. They played all day."
    grade = flesch_kincaid_grade(text)
    assert grade < 6.0


def test_complex_text_higher_grade():
    text = (
        "The epistemological underpinnings of phenomenological inquiry necessitate "
        "rigorous interrogation of intersubjective constitutive processes."
    )
    assert flesch_kincaid_grade(text) > flesch_kincaid_grade("The cat sat.")


def test_empty_text_returns_zero():
    assert flesch_kincaid_grade("") == 0.0

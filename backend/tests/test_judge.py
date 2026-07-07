from app.judge.verdict import compare_outputs, normalize_output


def test_normalize_output_strips_trailing_whitespace_per_line():
    assert normalize_output("1 2 3   \nhello \t\n") == "1 2 3\nhello"


def test_normalize_output_ignores_trailing_blank_lines():
    assert normalize_output("a\nb\n\n\n") == "a\nb"


def test_normalize_output_handles_empty_and_none():
    assert normalize_output("") == ""
    assert normalize_output(None) == ""


def test_compare_outputs_accepted_exact_match():
    assert compare_outputs("[0,1]\n", "[0,1]") is True


def test_compare_outputs_accepted_ignores_trailing_whitespace_and_blank_lines():
    assert compare_outputs("[0,1]   \n\n\n", "[0,1]\n") is True


def test_compare_outputs_wrong_answer():
    assert compare_outputs("[1,0]", "[0,1]") is False


def test_compare_outputs_wrong_answer_extra_content():
    assert compare_outputs("[0,1]\nextra line", "[0,1]") is False

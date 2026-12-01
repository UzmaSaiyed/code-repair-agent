from src.patcher import build_prompt


def test_prompt_contains_issue_error_and_file_text():
    prompt = build_prompt(
        "price is wrong",
        "FAILED tests/test_pricing.py::test_x",
        {"pricing.py": "def apply_discount(): pass"},
    )
    assert "price is wrong" in prompt
    assert "FAILED tests/test_pricing.py::test_x" in prompt
    assert "--- pricing.py ---" in prompt
    assert "Do not edit the tests" in prompt
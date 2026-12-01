from src.locator import failed_tests, find_related_files, traceback_files

OUTPUT = """F.
=== FAILURES ===
tests/test_pricing.py:5: AssertionError
=== short test summary info ===
FAILED tests/test_pricing.py::test_ten_percent_discount - assert 160.0 == 180.0
1 failed, 1 passed in 0.03s
"""


def make_project(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "pricing.py").write_text(
        "def apply_discount(price, percent):\n    return price\n", encoding="utf-8"
    )
    (tmp_path / "shipping.py").write_text(
        "def ship_cost(weight):\n    return weight\n", encoding="utf-8"
    )
    (tmp_path / "tests" / "test_pricing.py").write_text(
        "from pricing import apply_discount\n\n\n"
        "def test_ten_percent_discount():\n"
        "    assert apply_discount(200.0, 10) == 180.0\n",
        encoding="utf-8",
    )
    return tmp_path


def test_failed_tests_reads_the_short_summary():
    assert failed_tests(OUTPUT) == [("tests/test_pricing.py", "test_ten_percent_discount")]


def test_traceback_files_finds_source_files():
    output = "pricing.py:2: ZeroDivisionError\ntests/test_pricing.py:5: in test_x\n"
    assert "pricing.py" in traceback_files(output)


def test_related_files_puts_the_buggy_file_first(tmp_path):
    project = make_project(tmp_path)
    results = find_related_files(project, OUTPUT, "apply_discount returns the wrong price")
    assert results[0]["file"] == "pricing.py"
    assert results[0]["defines_called"] == ["apply_discount"]
    assert all(item["file"] != "shipping.py" for item in results)
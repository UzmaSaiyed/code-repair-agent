import src.benchmark as bench
from src.sandbox import TestRun as FakeRun


def test_classify_separates_the_three_cases():
    assert bench.classify("fixed", True) == "fixed"
    assert bench.classify("fixed", False) == "visible_only"
    assert bench.classify("failed", False) == "unfixed"


def test_summary_ignores_errors_in_the_averages():
    results = [
        {"outcome": "fixed", "llm_calls": 1, "seconds": 10},
        {"outcome": "visible_only", "llm_calls": 3, "seconds": 30},
        {"outcome": "error", "llm_calls": 0, "seconds": 0},
    ]
    summary = bench.summarize(results)
    assert (summary["fixed"], summary["visible_only"], summary["errors"]) == (1, 1, 1)
    assert summary["avg_llm_calls"] == 2.0
    assert summary["avg_seconds"] == 20.0


def test_hidden_tests_are_copied_into_a_separate_folder(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "hidden_tests").mkdir(parents=True)
    (repo / "hidden_tests" / "test_hidden.py").write_text("x = 1\n", encoding="utf-8")
    work = tmp_path / "work" / "repo"
    (work / "tests").mkdir(parents=True)
    seen = {}

    def fake_run(project):
        seen["files"] = sorted(path.name for path in (project / "tests").iterdir())
        return FakeRun(passed=True, timed_out=False, output="")

    monkeypatch.setattr(bench, "run_tests", fake_run)
    assert bench.hidden_tests_pass(work, repo) is True
    assert seen["files"] == ["test_hidden.py"]
    assert not (work / "tests" / "test_hidden.py").exists()
import json
from pathlib import Path

import src.agent_graph as graph_module
import src.repair as repair_module
from src.patcher import Patch
from src.sandbox import TestRun as FakeRun


def make_repo(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "project" / "tests").mkdir(parents=True)
    (repo / "project" / "pricing.py").write_text("bug\n", encoding="utf-8")
    (repo / "meta.json").write_text(json.dumps({"issue": "wrong price"}), encoding="utf-8")
    monkeypatch.setattr(repair_module, "WORK_ROOT", tmp_path / "work")
    return repo


def fake_tests(project):
    text = (Path(project) / "pricing.py").read_text(encoding="utf-8")
    return FakeRun(passed=text == "fixed\n", timed_out=False, output="failing")


def fake_patches(*contents):
    patches = iter(
        Patch(file="pricing.py", new_content=text, explanation=f"try {number}")
        for number, text in enumerate(contents, start=1)
    )
    return lambda *args, **kwargs: next(patches)


def test_graph_retries_then_fixes(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, monkeypatch)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(graph_module, "propose_patch", fake_patches("still bug\n", "fixed\n"))
    result = graph_module.run_graph(repo)
    assert result["status"] == "fixed"
    assert result["attempt"] == 2


def test_graph_stops_after_max_attempts(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, monkeypatch)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(graph_module, "propose_patch", fake_patches("a\n", "b\n", "c\n", "fixed\n"))
    result = graph_module.run_graph(repo, max_attempts=3)
    assert result["status"] == "failed"
    assert result["attempt"] == 3


def test_graph_does_not_apply_a_rejected_patch(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, monkeypatch)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(graph_module, "propose_patch", fake_patches("fixed\n"))
    result = graph_module.run_graph(repo, require_approval=True, ask=lambda patch: False)
    assert result["status"] == "rejected_by_user"
    assert (tmp_path / "work" / "repo" / "pricing.py").read_text(encoding="utf-8") == "bug\n"


def test_graph_applies_an_approved_patch(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, monkeypatch)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(graph_module, "propose_patch", fake_patches("fixed\n"))
    result = graph_module.run_graph(repo, require_approval=True, ask=lambda patch: True)
    assert result["status"] == "fixed"


def test_graph_uses_the_crew_when_asked(tmp_path, monkeypatch):
    import src.crew_patcher as crew_module

    repo = make_repo(tmp_path, monkeypatch)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(
        crew_module,
        "propose_with_crew",
        lambda *args: (Patch(file="pricing.py", new_content="fixed\n", explanation="crew"), 7),
    )
    result = graph_module.run_graph(repo, use_crew=True)
    assert result["status"] == "fixed"
    assert result["llm_requests"] == 7
import json

import src.repair as repair_module
from src.patcher import Patch, build_prompt
from src.repair import apply_patch
from src.sandbox import TestRun as FakeRun


def make_project(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "pricing.py").write_text("old\n", encoding="utf-8")
    (tmp_path / "tests" / "test_pricing.py").write_text("old\n", encoding="utf-8")
    return tmp_path


def test_apply_patch_writes_a_source_file(tmp_path):
    project = make_project(tmp_path)
    assert apply_patch(project, Patch(file="pricing.py", new_content="new\n", explanation="x")) is None
    assert (project / "pricing.py").read_text(encoding="utf-8") == "new\n"


def test_apply_patch_refuses_test_files_and_outside_paths(tmp_path):
    project = make_project(tmp_path)
    assert apply_patch(project, Patch(file="tests/test_pricing.py", new_content="x", explanation="x"))
    assert apply_patch(project, Patch(file="../other.py", new_content="x", explanation="x"))
    assert (project / "tests" / "test_pricing.py").read_text(encoding="utf-8") == "old\n"


def test_prompt_includes_earlier_attempts():
    prompt = build_prompt("issue", "out", {}, [{"explanation": "changed 10 to 5", "result": "still failing"}])
    assert "changed 10 to 5" in prompt
    assert "still failing" in prompt


def test_repair_retries_until_tests_pass(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "project" / "tests").mkdir(parents=True)
    (repo / "project" / "pricing.py").write_text("bug\n", encoding="utf-8")
    (repo / "meta.json").write_text(json.dumps({"issue": "wrong price"}), encoding="utf-8")
    monkeypatch.setattr(repair_module, "WORK_ROOT", tmp_path / "work")

    patches = iter([
        Patch(file="pricing.py", new_content="still bug\n", explanation="first try"),
        Patch(file="pricing.py", new_content="fixed\n", explanation="second try"),
    ])
    monkeypatch.setattr(repair_module, "propose_patch", lambda *args, **kwargs: next(patches))
    monkeypatch.setattr(
        repair_module,
        "run_tests",
        lambda project: FakeRun(
            passed=(project / "pricing.py").read_text(encoding="utf-8") == "fixed\n",
            timed_out=False,
            output="failing",
        ),
    )

    result = repair_module.repair(repo)
    assert result["fixed"] is True
    assert result["attempts"] == 2
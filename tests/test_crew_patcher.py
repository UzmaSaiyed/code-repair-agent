import src.crew_patcher as crew_module
import src.repair as repair_module
from src.sandbox import TestRun as FakeRun


def make_project(tmp_path):
    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    (project / "pricing.py").write_text("old\n", encoding="utf-8")
    (project / "tests" / "test_pricing.py").write_text("visible\n", encoding="utf-8")
    return project


def tools_by_name(project):
    return {item.name: item for item in crew_module.make_tools(project)}


def test_read_file_stays_inside_the_project(tmp_path):
    tools = tools_by_name(make_project(tmp_path))
    assert tools["read_file"].run(path="pricing.py") == "old\n"
    assert "No such file" in tools["read_file"].run(path="../outside.py")


def test_list_files_hides_tests(tmp_path):
    tools = tools_by_name(make_project(tmp_path))
    assert tools["list_files"].run() == "pricing.py"


def test_try_patch_uses_a_scratch_copy(tmp_path, monkeypatch):
    project = make_project(tmp_path)
    monkeypatch.setattr(repair_module, "WORK_ROOT", tmp_path / "work")
    seen = {}

    def fake_run(scratch):
        seen["code"] = (scratch / "pricing.py").read_text(encoding="utf-8")
        seen["tests"] = sorted(path.name for path in (scratch / "tests").iterdir())
        return FakeRun(passed=True, timed_out=False, output="1 passed")

    monkeypatch.setattr(crew_module, "run_tests", fake_run)
    answer = crew_module.make_tools(project)[2].run(file="pricing.py", new_content="new\n", extra_tests="x = 1\n")
    assert "all tests passed: True" in answer
    assert seen["code"] == "new\n"
    assert seen["tests"] == ["test_pricing.py", "test_review_extra.py"]
    assert (project / "pricing.py").read_text(encoding="utf-8") == "old\n"


def test_try_patch_refuses_to_edit_tests(tmp_path, monkeypatch):
    project = make_project(tmp_path)
    monkeypatch.setattr(repair_module, "WORK_ROOT", tmp_path / "work")
    answer = crew_module.make_tools(project)[2].run(file="tests/test_pricing.py", new_content="x", extra_tests="")
    assert "not allowed" in answer
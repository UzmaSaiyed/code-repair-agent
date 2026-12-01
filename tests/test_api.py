import json
from pathlib import Path

from fastapi.testclient import TestClient

import src.agent_graph as graph_module
import src.api as api_module
import src.repair as repair_module
from src.patcher import Patch
from src.sandbox import TestRun as FakeRun


def setup_repo(tmp_path, monkeypatch, contents):
    folder = tmp_path / "repos"
    repo = folder / "demo"
    (repo / "project" / "tests").mkdir(parents=True)
    (repo / "project" / "pricing.py").write_text("bug\n", encoding="utf-8")
    (repo / "meta.json").write_text(json.dumps({"issue": "wrong price"}), encoding="utf-8")
    monkeypatch.setattr(api_module, "REPO_FOLDERS", [folder])
    monkeypatch.setattr(repair_module, "WORK_ROOT", tmp_path / "work")

    def fake_tests(project):
        text = (Path(project) / "pricing.py").read_text(encoding="utf-8")
        return FakeRun(passed=text == "fixed\n", timed_out=False, output="failing")

    patches = iter(Patch(file="pricing.py", new_content=text, explanation="try") for text in contents)
    monkeypatch.setattr(graph_module, "run_tests", fake_tests)
    monkeypatch.setattr(graph_module, "propose_patch", lambda *args, **kwargs: next(patches))
    return TestClient(api_module.app)


def test_repos_are_listed(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, [])
    assert client.get("/repos").json() == ["demo"]


def test_start_waits_for_approval_and_shows_a_diff(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, ["fixed\n"])
    started = client.post("/repairs", json={"repo": "demo"}).json()
    assert started["status"] == "waiting_for_approval"
    assert "-bug" in started["diff"] and "+fixed" in started["diff"]
    assert (tmp_path / "work" / "demo" / "pricing.py").read_text(encoding="utf-8") == "bug\n"


def test_approving_applies_the_patch(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, ["fixed\n"])
    repair_id = client.post("/repairs", json={"repo": "demo"}).json()["id"]
    done = client.post(f"/repairs/{repair_id}/decision", json={"approve": True}).json()
    assert done["status"] == "fixed"
    assert client.get(f"/repairs/{repair_id}").json()["status"] == "fixed"


def test_rejecting_changes_nothing(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, ["fixed\n"])
    repair_id = client.post("/repairs", json={"repo": "demo"}).json()["id"]
    done = client.post(f"/repairs/{repair_id}/decision", json={"approve": False}).json()
    assert done["status"] == "rejected_by_user"
    assert (tmp_path / "work" / "demo" / "pricing.py").read_text(encoding="utf-8") == "bug\n"


def test_a_second_patch_is_asked_for_after_a_failed_first_one(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, ["still bug\n", "fixed\n"])
    repair_id = client.post("/repairs", json={"repo": "demo"}).json()["id"]
    second = client.post(f"/repairs/{repair_id}/decision", json={"approve": True}).json()
    assert second["status"] == "waiting_for_approval"
    assert second["attempt"] == 2
    assert client.post(f"/repairs/{repair_id}/decision", json={"approve": True}).json()["status"] == "fixed"


def test_bad_requests_are_refused(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, ["fixed\n"])
    assert client.post("/repairs", json={"repo": "../etc"}).status_code == 404
    assert client.get("/repairs/nope").status_code == 404
    repair_id = client.post("/repairs", json={"repo": "demo"}).json()["id"]
    client.post(f"/repairs/{repair_id}/decision", json={"approve": True})
    assert client.post(f"/repairs/{repair_id}/decision", json={"approve": True}).status_code == 409


def test_a_failing_model_call_gives_a_clear_error(tmp_path, monkeypatch):
    client = setup_repo(tmp_path, monkeypatch, [])

    def broken(*args, **kwargs):
        raise RuntimeError("429 RESOURCE_EXHAUSTED per day")

    monkeypatch.setattr(graph_module, "propose_patch", broken)
    response = client.post("/repairs", json={"repo": "demo"})
    assert response.status_code == 502
    assert "quota is used up" in response.json()["detail"]


def test_a_finished_repair_is_saved_once_and_a_waiting_one_is_not(tmp_path, monkeypatch):
    saved = []
    client = setup_repo(tmp_path, monkeypatch, ["fixed\n"])
    monkeypatch.setattr(api_module, "save_record", lambda record: saved.append(record))
    api_module.SAVED.clear()
    repair_id = client.post("/repairs", json={"repo": "demo"}).json()["id"]
    assert saved == []
    client.post(f"/repairs/{repair_id}/decision", json={"approve": True})
    client.get(f"/repairs/{repair_id}")
    assert len(saved) == 1
    assert saved[0]["repo"] == "demo" and saved[0]["status"] == "fixed"
import difflib
from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

from src.agent_graph import build_graph, start_state


def make_diff(work_dir: str, patch: dict) -> str:
    """Unified diff between the current file and the proposed new content."""
    root = Path(work_dir).resolve()
    target = (root / patch["file"]).resolve()
    if root not in target.parents or not target.is_file():
        return "(the proposed file was not found in the project)"
    old = target.read_text(encoding="utf-8").splitlines()
    new = patch["new_content"].splitlines()
    lines = difflib.unified_diff(old, new, fromfile=patch["file"], tofile=patch["file"] + " (proposed)", lineterm="")
    return "\n".join(lines)


class RepairSession:
    """One repair run. It stops before applying a patch and waits for a decision."""

    def __init__(self, repo_dir, use_crew: bool = False, max_attempts: int = 3):
        self.id = uuid4().hex[:8]
        self.repo_name = Path(repo_dir).name
        self.use_crew = use_crew
        self.graph = build_graph()
        self.config = {"configurable": {"thread_id": self.id}}
        self.result = self.graph.invoke(start_state(repo_dir, max_attempts, True, use_crew), self.config)

    @property
    def waiting(self) -> bool:
        return "__interrupt__" in self.result

    def decide(self, approve: bool) -> None:
        self.result = self.graph.invoke(Command(resume=approve), self.config)

    def view(self) -> dict:
        result = self.result
        data = {
            "id": self.id,
            "status": "waiting_for_approval" if self.waiting else result["status"],
            "attempt": result["attempt"],
            "llm_requests": result["llm_requests"],
            "history": result["history"],
        }
        if self.waiting:
            patch = result["__interrupt__"][0].value
            data["patch"] = patch
            data["diff"] = make_diff(result["work_dir"], patch)
        return data
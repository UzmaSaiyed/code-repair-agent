import argparse
import json
import shutil
from pathlib import Path

from src.patcher import Patch, propose_patch
from src.sandbox import run_tests

WORK_ROOT = Path("outputs") / "work"


def copy_project(repo: Path) -> Path:
    """Copy the project so the original benchmark files are never changed."""
    work = WORK_ROOT / repo.name
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(
        repo / "project", work, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache")
    )
    return work


def apply_patch(project: Path, patch: Patch) -> str | None:
    """Write the patch. Return a reason if the patch is not allowed."""
    root = project.resolve()
    target = (project / patch.file).resolve()
    if root not in target.parents:
        return "the file is outside the project"
    relative = target.relative_to(root)
    if "tests" in relative.parts or target.name.startswith("test_"):
        return "the patch edits a test file"
    if not target.is_file():
        return "the file does not exist"
    target.write_text(patch.new_content, encoding="utf-8", newline="\n")
    return None


def repair(repo_dir, max_attempts: int = 3) -> dict:
    repo = Path(repo_dir)
    issue = json.loads((repo / "meta.json").read_text(encoding="utf-8"))["issue"]
    work = copy_project(repo)

    run = run_tests(work)
    history = []
    if run.passed:
        return {"fixed": True, "attempts": 0, "history": history}

    for attempt in range(1, max_attempts + 1):
        patch = propose_patch(work, run.output, issue, history)
        problem = apply_patch(work, patch)
        if problem:
            history.append({"explanation": patch.explanation, "result": f"Rejected: {problem}."})
            continue
        run = run_tests(work)
        history.append({"explanation": patch.explanation, "result": run.output[-1500:]})
        if run.passed:
            return {"fixed": True, "attempts": attempt, "history": history}
    return {"fixed": False, "attempts": max_attempts, "history": history}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_dir", help="folder with project/ and meta.json")
    args = parser.parse_args()

    result = repair(args.repo_dir)
    print("fixed:", result["fixed"], "| attempts:", result["attempts"])
    for number, item in enumerate(result["history"], start=1):
        print(f"attempt {number}: {item['explanation']}")


if __name__ == "__main__":
    main()
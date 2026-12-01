import argparse
import ast
import json
import re
from pathlib import Path

from src.sandbox import run_tests

STOP_WORDS = {
    "this", "that", "with", "from", "when", "should", "gives", "give", "returns",
    "return", "wrong", "instead", "does", "have", "been", "into", "than", "then",
    "they", "them", "what", "which", "there", "their", "will", "would", "about",
    "after", "before", "error", "fails", "failing", "expected", "actual",
}
SKIPPED_FOLDERS = {"tests", "venv", ".venv", "__pycache__", "site-packages"}


def failed_tests(output: str) -> list[tuple[str, str]]:
    """Return (test file, test function) pairs from pytest's short summary."""
    pairs = []
    for match in re.finditer(r"^FAILED (\S+?)::(\S+)", output, re.MULTILINE):
        test_name = match.group(2).split("::")[-1].split("[")[0]
        pairs.append((match.group(1), test_name))
    return pairs


def traceback_files(output: str) -> set[str]:
    """Files named in traceback lines such as 'pricing.py:2: ZeroDivisionError'."""
    return set(re.findall(r"^([\w./-]+\.py):\d+:", output, re.MULTILINE))


def source_files(project: Path) -> list[Path]:
    """Python files in the project that are not tests."""
    files = []
    for path in project.rglob("*.py"):
        relative = path.relative_to(project)
        if SKIPPED_FOLDERS & set(relative.parts):
            continue
        if path.name.startswith("test_") or path.name.endswith("_test.py") or path.name == "conftest.py":
            continue
        files.append(path)
    return files


def parse(text: str):
    try:
        return ast.parse(text)
    except SyntaxError:
        return None


def called_names(test_text: str, test_name: str) -> set[str]:
    """Names of the functions that one test function calls."""
    tree = parse(test_text)
    names = set()
    if tree is None:
        return names
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == test_name:
            for inner in ast.walk(node):
                if isinstance(inner, ast.Call):
                    if isinstance(inner.func, ast.Name):
                        names.add(inner.func.id)
                    elif isinstance(inner.func, ast.Attribute):
                        names.add(inner.func.attr)
    return names


def defined_names(text: str) -> set[str]:
    """Names of the functions and classes defined in a file."""
    tree = parse(text)
    if tree is None:
        return set()
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    return {node.name for node in ast.walk(tree) if isinstance(node, kinds)}


def issue_keywords(issue: str) -> set[str]:
    words = re.findall(r"[A-Za-z_]{4,}", issue.lower())
    return {word for word in words if word not in STOP_WORDS}


def find_related_files(project_dir, test_output: str, issue: str, limit: int = 3) -> list[dict]:
    """Rank source files by how likely they are to contain the bug."""
    project = Path(project_dir)

    called = set()
    for test_path, test_name in failed_tests(test_output):
        test_file = project / test_path
        if test_file.is_file():
            called |= called_names(test_file.read_text(encoding="utf-8"), test_name)

    in_traceback = traceback_files(test_output)
    keywords = issue_keywords(issue)

    scored = []
    for path in source_files(project):
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(project).as_posix()
        defines_called = sorted(called & defined_names(text))
        keyword_hits = sorted(word for word in keywords if word in text.lower())
        score = 3 * len(defines_called) + len(keyword_hits) + (2 if relative in in_traceback else 0)
        if score:
            scored.append(
                {"file": relative, "score": score, "defines_called": defines_called, "keywords": keyword_hits}
            )
    return sorted(scored, key=lambda item: -item["score"])[:limit]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_dir", help="folder with project/ and meta.json")
    args = parser.parse_args()

    repo = Path(args.repo_dir)
    issue = json.loads((repo / "meta.json").read_text(encoding="utf-8"))["issue"]
    run = run_tests(repo / "project")
    for item in find_related_files(repo / "project", run.output, issue):
        print(item)


if __name__ == "__main__":
    main()
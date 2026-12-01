import argparse
import json
import os
import shutil
import time
from pathlib import Path

from src.agent_graph import run_graph
from src.patcher import DEFAULT_MODEL
from src.sandbox import run_tests

REPOS_DIR = Path("benchmark") / "repos"
RESULTS_DIR = Path("results")


def classify(status: str, hidden_passed: bool) -> str:
    """fixed = visible and hidden tests pass; visible_only = hidden tests still fail."""
    if status != "fixed":
        return "unfixed"
    return "fixed" if hidden_passed else "visible_only"


def hidden_tests_pass(work_dir: Path, repo: Path) -> bool:
    """Run the hidden tests against the patched copy of the project."""
    check = work_dir.with_name(work_dir.name + "_hidden")
    if check.exists():
        shutil.rmtree(check)
    shutil.copytree(work_dir, check)
    for test_file in (repo / "hidden_tests").glob("*.py"):
        shutil.copy(test_file, check / "tests" / test_file.name)
    return run_tests(check).passed


def run_one(repo: Path, use_crew: bool = False) -> dict:
    started = time.time()
    result = run_graph(repo, use_crew=use_crew)
    seconds = round(time.time() - started, 1)
    hidden = False
    if result["status"] == "fixed":
        hidden = hidden_tests_pass(Path(result["work_dir"]), repo)
    return {
        "repo": repo.name,
        "outcome": classify(result["status"], hidden),
        "llm_calls": result["llm_requests"],
        "attempts": result["attempt"],
        "seconds": seconds,
        "explanations": [item["explanation"] for item in result["history"]],
    }


def summarize(results: list[dict]) -> dict:
    done = [item for item in results if item["outcome"] != "error"]
    count = lambda name: sum(item["outcome"] == name for item in results)
    return {
        "repos": len(results),
        "fixed": count("fixed"),
        "visible_only": count("visible_only"),
        "unfixed": count("unfixed"),
        "errors": count("error"),
        "avg_llm_calls": round(sum(item["llm_calls"] for item in done) / len(done), 2) if done else 0,
        "avg_seconds": round(sum(item["seconds"] for item in done) / len(done), 1) if done else 0,
    }


def to_markdown(label: str, model: str, results: list[dict]) -> str:
    summary = summarize(results)
    lines = [
        f"# Benchmark: {label}",
        "",
        f"Model: {model}. Repos: {summary['repos']}.",
        "",
        "| Outcome | Repos |",
        "|---|---|",
        f"| fixed (visible and hidden tests pass) | {summary['fixed']} |",
        f"| visible_only (visible pass, hidden fail) | {summary['visible_only']} |",
        f"| unfixed (visible tests still fail) | {summary['unfixed']} |",
        f"| error (API or sandbox problem, rerun) | {summary['errors']} |",
        "",
        f"Average LLM calls per repo: {summary['avg_llm_calls']}. Average time per repo: {summary['avg_seconds']} s.",
        "",
        "| Repo | Outcome | LLM calls | Seconds |",
        "|---|---|---|---|",
    ]
    for item in results:
        lines.append(f"| {item['repo']} | {item['outcome']} | {item['llm_calls']} | {item['seconds']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", required=True, help="name for this run, e.g. langgraph_only")
    parser.add_argument("--only", help="run one repo, e.g. 04_slug")
    parser.add_argument("--pause", type=float, default=3.0, help="seconds to wait between repos")
    parser.add_argument("--repos-dir", default=str(REPOS_DIR), help="folder with the repos to run")
    parser.add_argument("--crew", action="store_true", help="use the CrewAI crew to write patches")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(exist_ok=True)
    json_path = RESULTS_DIR / f"benchmark_{args.label}.json"
    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
    saved = json.loads(json_path.read_text(encoding="utf-8"))["results"] if json_path.exists() else []
    results = {item["repo"]: item for item in saved}

    repos = sorted(path for path in Path(args.repos_dir).iterdir() if path.is_dir())
    if args.only:
        repos = [path for path in repos if path.name == args.only]

    for repo in repos:
        if repo.name in results and results[repo.name]["outcome"] != "error":
            continue
        print(f"running {repo.name} ...", flush=True)
        try:
            results[repo.name] = run_one(repo, args.crew)
        except Exception as error:
            results[repo.name] = {
                "repo": repo.name, "outcome": "error", "llm_calls": 0, "seconds": 0,
                "explanations": [], "error": f"{type(error).__name__}: {str(error)[:200]}",
            }
        print(f"  {results[repo.name]['outcome']}", flush=True)
        ordered = [results[name] for name in sorted(results)]
        json_path.write_text(
            json.dumps({"label": args.label, "model": model, "results": ordered}, indent=2),
            encoding="utf-8",
        )
        time.sleep(args.pause)

    ordered = [results[name] for name in sorted(results)]
    (RESULTS_DIR / f"benchmark_{args.label}.md").write_text(
        to_markdown(args.label, model, ordered), encoding="utf-8"
    )
    print(json.dumps(summarize(ordered), indent=2))


if __name__ == "__main__":
    main()
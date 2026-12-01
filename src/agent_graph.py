import argparse
import json
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from src.patcher import Patch, propose_patch
from src.repair import apply_patch, copy_project
from src.sandbox import run_tests


class RepairState(TypedDict):
    repo_dir: str
    issue: str
    work_dir: str
    test_output: str
    passed: bool
    attempt: int
    max_attempts: int
    require_approval: bool
    use_crew: bool
    llm_requests: int
    patch: dict
    history: list
    status: str


def setup(state: RepairState) -> dict:
    repo = Path(state["repo_dir"])
    issue = json.loads((repo / "meta.json").read_text(encoding="utf-8"))["issue"]
    work = copy_project(repo)
    run = run_tests(work)
    return {
        "issue": issue,
        "work_dir": str(work),
        "test_output": run.output,
        "passed": run.passed,
        "status": "already_passing" if run.passed else "started",
    }

def propose(state: RepairState) -> dict:
    args = (state["work_dir"], state["test_output"], state["issue"], state["history"])
    if state["use_crew"]:
        from src.crew_patcher import propose_with_crew

        patch, requests = propose_with_crew(*args)
    else:
        patch, requests = propose_patch(*args), 1
    return {
        "patch": patch.model_dump(),
        "attempt": state["attempt"] + 1,
        "llm_requests": state["llm_requests"] + requests,
    }

def approve(state: RepairState) -> dict:
    if not state["require_approval"]:
        return {}
    allowed = interrupt(state["patch"])
    return {} if allowed else {"status": "rejected_by_user"}


def apply_and_test(state: RepairState) -> dict:
    patch = Patch(**state["patch"])
    problem = apply_patch(Path(state["work_dir"]), patch)
    if problem:
        entry = {"explanation": patch.explanation, "result": f"Rejected: {problem}."}
        passed, output = False, state["test_output"]
    else:
        run = run_tests(state["work_dir"])
        passed, output = run.passed, run.output
        entry = {"explanation": patch.explanation, "result": output[-1500:]}
    if passed:
        status = "fixed"
    elif state["attempt"] >= state["max_attempts"]:
        status = "failed"
    else:
        status = "retrying"
    return {"passed": passed, "test_output": output, "history": state["history"] + [entry], "status": status}


def after_setup(state: RepairState) -> str:
    return END if state["passed"] else "propose"


def after_approve(state: RepairState) -> str:
    return END if state["status"] == "rejected_by_user" else "apply_and_test"


def after_test(state: RepairState) -> str:
    return "propose" if state["status"] == "retrying" else END


def build_graph():
    graph = StateGraph(RepairState)
    graph.add_node("setup", setup)
    graph.add_node("propose", propose)
    graph.add_node("approve", approve)
    graph.add_node("apply_and_test", apply_and_test)
    graph.add_edge(START, "setup")
    graph.add_conditional_edges("setup", after_setup, ["propose", END])
    graph.add_edge("propose", "approve")
    graph.add_conditional_edges("approve", after_approve, ["apply_and_test", END])
    graph.add_conditional_edges("apply_and_test", after_test, ["propose", END])
    return graph.compile(checkpointer=MemorySaver())

def start_state(repo_dir, max_attempts: int, require_approval: bool, use_crew: bool = False) -> dict:
    return {
        "repo_dir": str(repo_dir),
        "attempt": 0,
        "max_attempts": max_attempts,
        "require_approval": require_approval,
        "use_crew": use_crew,
        "llm_requests": 0,
        "history": [],
        "status": "started",
    }


def run_graph(repo_dir, max_attempts: int = 3, require_approval: bool = False, ask=None, use_crew: bool = False) -> dict:
    """Run the repair graph. If approval is on, ask(patch) -> bool decides each patch."""
    graph = build_graph()
    config = {"configurable": {"thread_id": Path(repo_dir).name}}
    result = graph.invoke(start_state(repo_dir, max_attempts, require_approval, use_crew), config)
    while "__interrupt__" in result:
        patch = result["__interrupt__"][0].value
        result = graph.invoke(Command(resume=bool(ask(patch))), config)
    return result



def ask_in_terminal(patch: dict) -> bool:
    print(f"\nProposed change to {patch['file']}: {patch['explanation']}")
    print(patch["new_content"])
    return input("Apply this patch? [y/n] ").strip().lower() == "y"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_dir", help="folder with project/ and meta.json")
    parser.add_argument("--approve", action="store_true", help="ask before applying each patch")
    parser.add_argument("--crew", action="store_true", help="use the CrewAI crew to write each patch")
    args = parser.parse_args()

    result = run_graph(args.repo_dir, require_approval=args.approve, ask=ask_in_terminal, use_crew=args.crew)
    print("status:", result["status"], "| attempts:", result["attempt"], "| LLM requests:", result["llm_requests"])
    for number, item in enumerate(result["history"], start=1):
        print(f"attempt {number}: {item['explanation']}")


if __name__ == "__main__":
    main()
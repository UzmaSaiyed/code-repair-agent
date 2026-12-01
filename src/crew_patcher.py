import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")

import shutil
import logging
from pathlib import Path

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool

from src import repair
from src.locator import find_related_files, source_files
from src.patcher import DEFAULT_MODEL, Patch
from src.sandbox import run_tests
logging.getLogger("crewai.llms.base_llm").setLevel(logging.ERROR)

def make_tools(project_dir):
    """Tools the agents may use. All of them stay inside the project folder."""
    project = Path(project_dir)
    root = project.resolve()

    def inside(path: str):
        target = (root / path).resolve()
        return target if root in target.parents and target.is_file() else None

    @tool("list_files")
    def list_files() -> str:
        """List the Python source files of the project. Test files are not included."""
        return "\n".join(sorted(path.relative_to(root).as_posix() for path in source_files(root)))

    @tool("read_file")
    def read_file(path: str) -> str:
        """Read one file of the project. The path is relative to the project folder."""
        target = inside(path)
        if target is None:
            return f"No such file in the project: {path}"
        return target.read_text(encoding="utf-8", errors="replace")

    @tool("try_patch")
    def try_patch(file: str, new_content: str, extra_tests: str) -> str:
        """Apply a patch to a scratch copy of the project, add the extra pytest tests,
        run all tests in the sandbox and return the result. Nothing in the real project changes."""
        scratch = repair.WORK_ROOT / (project.name + "_review")
        if scratch.exists():
            shutil.rmtree(scratch)
        shutil.copytree(project, scratch, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        problem = repair.apply_patch(scratch, Patch(file=file, new_content=new_content, explanation=""))
        if problem:
            return f"The patch is not allowed: {problem}."
        (scratch / "tests").mkdir(exist_ok=True)
        (scratch / "tests" / "test_review_extra.py").write_text(extra_tests, encoding="utf-8", newline="\n")
        run = run_tests(scratch)
        return f"all tests passed: {run.passed}\n{run.output[-2500:]}"

    return [list_files, read_file, try_patch]


def make_llm() -> LLM:
    if "GEMINI_API_KEY" not in os.environ:
        raise SystemExit("Set GEMINI_API_KEY in this PowerShell window first.")
    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
    return LLM(model=f"gemini/{model}", api_key=os.environ["GEMINI_API_KEY"])

def build_crew(project_dir, test_output: str, issue: str, history: list) -> tuple[Crew, Task, Task]:
    list_files, read_file, try_patch = make_tools(project_dir)
    llm = make_llm()
    hint = find_related_files(project_dir, test_output, issue)
    hint_text = ", ".join(item["file"] for item in hint) or "none"
    code_text = "\n\n".join(
        f"--- {item['file']} ---\n{(Path(project_dir) / item['file']).read_text(encoding='utf-8')}"
        for item in hint
    ) or "none"
    earlier = "\n".join(
        f"Attempt {number}: {item['explanation']}\nResult: {item['result']}"
        for number, item in enumerate(history, start=1)
    ) or "none"

    locator = Agent(
        role="Locator",
        goal="Find which file and which function contain the bug.",
        backstory="You read code carefully and find the real cause of a failing test.",
        tools=[list_files, read_file], llm=llm, allow_delegation=False, max_iter=4,
    )
    fixer = Agent(
        role="Fixer",
        goal="Write a correct fix for the bug in the source code.",
        backstory="You fix the cause of the bug, not only the examples in the tests.",
        tools=[read_file], llm=llm, allow_delegation=False, max_iter=4,
    )
    reviewer = Agent(
        role="Reviewer",
        goal="Check the fix against edge cases before it is accepted.",
        backstory="You write extra pytest tests for the behaviour the issue describes, run them, and improve the fix.",
        tools=[read_file, try_patch], llm=llm, allow_delegation=False, max_iter=6,
    )

    locate = Task(
        description=(
            f"Issue: {issue}\n\nFailing test output (end of it):\n{test_output[-2500:]}\n\n"
            f"A simple search suggests these files: {hint_text}. Earlier attempts:\n{earlier}\n\n"
            f"Contents of those files:\n{code_text}\n\n"
            "Only use your tools if you need another file. "
            "Say which file and function contain the bug and what is wrong."
        ),
        expected_output="The file, the function, and one or two sentences on the cause.",
        agent=locator,
    )
    fix = Task(
        description=(
            f"Contents of the likely files:\n{code_text}\n\n"
            "Write the fix. Do not edit tests and do not special-case the values used in the tests. "
            "Return the complete new content of the one file you change."
        ),
        expected_output="A patch with the file path, the complete new file content and a one-sentence explanation.",
        agent=fixer, context=[locate], output_pydantic=Patch,
    )
    review = Task(
        description=(
            f"Issue: {issue}\n\nWrite 3 to 5 extra pytest tests for the behaviour the issue describes, "
            "including edge cases the existing tests do not cover. Import from the project modules directly "
            "(for example: from pricing import apply_discount). Run them with the try_patch tool together with "
            "the Fixer's patch. If a test fails because the patch is wrong, fix the patch and try again. "
            "If a test fails because the test itself is wrong, fix the test. "
            "Return the final patch: the complete new content of the one file you change."
        ),
        expected_output="A patch with the file path, the complete new file content and a one-sentence explanation.",
        agent=reviewer, context=[fix], output_pydantic=Patch,
    )
    crew = Crew(
        agents=[locator, fixer, reviewer], tasks=[locate, fix, review],
        process=Process.sequential, max_rpm=8, verbose=False,
    )
    return crew, fix, review


def propose_with_crew(project_dir, test_output: str, issue: str, history: list) -> tuple[Patch, int]:
    """Run the crew. Returns the patch and the number of LLM requests it used."""
    crew, fix, review = build_crew(project_dir, test_output, issue, history)
    result = crew.kickoff()
    requests = crew.usage_metrics.successful_requests
    patch = result.pydantic or (fix.output.pydantic if fix.output else None)
    if patch is None:
        raise RuntimeError("the crew did not return a patch")
    return patch, requests
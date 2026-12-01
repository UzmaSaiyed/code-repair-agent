import argparse
import json
import os
from pathlib import Path

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from src.locator import find_related_files
from src.sandbox import run_tests

DEFAULT_MODEL = "gemini-3.5-flash-lite"


class Patch(BaseModel):
    file: str = Field(description="Path of the file to change, relative to the project folder")
    new_content: str = Field(description="The complete new content of that file")
    explanation: str = Field(description="One sentence: what was wrong")

def build_prompt(issue: str, test_output: str, files: dict[str, str], history=None) -> str:
    parts = [
        "You are fixing a bug in a small Python project.",
        f"Issue: {issue}",
        "Failing test output (end of it):",
        test_output[-3000:],
        "Files that may contain the bug:",
    ]
    for name, text in files.items():
        parts.append(f"--- {name} ---\n{text}")
    for number, item in enumerate(history or [], start=1):
        parts.append(
            f"Earlier attempt {number} changed the code like this: {item['explanation']}\n"
            f"Result after that attempt:\n{item['result']}"
        )
    parts.append(
        "Fix the bug in the source code. Do not edit the tests. "
        "Do not special-case the values used in the tests. "
        "Return the full new content of the one file you change."
    )
    return "\n\n".join(parts)


def get_model():
    if "GEMINI_API_KEY" not in os.environ:
        raise SystemExit("Set GEMINI_API_KEY in this PowerShell window first.")
    llm = ChatGoogleGenerativeAI(
        model=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL),
        google_api_key=os.environ["GEMINI_API_KEY"],
    )
    return llm.with_structured_output(Patch)

def propose_patch(project_dir, test_output: str, issue: str, history=None) -> Patch:
    project = Path(project_dir)
    related = find_related_files(project, test_output, issue)
    files = {item["file"]: (project / item["file"]).read_text(encoding="utf-8") for item in related}
    return get_model().invoke(build_prompt(issue, test_output, files, history))



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_dir", help="folder with project/ and meta.json")
    args = parser.parse_args()

    repo = Path(args.repo_dir)
    issue = json.loads((repo / "meta.json").read_text(encoding="utf-8"))["issue"]
    run = run_tests(repo / "project")
    patch = propose_patch(repo / "project", run.output, issue)
    print("file:", patch.file)
    print("explanation:", patch.explanation)
    print(patch.new_content)


if __name__ == "__main__":
    main()
import argparse
import subprocess
from dataclasses import dataclass
from pathlib import Path

IMAGE = "repair-sandbox"
TEST_TIMEOUT_SECONDS = 30
MEMORY_LIMIT = "256m"
MAX_OUTPUT_CHARS = 8000


@dataclass
class TestRun:
    passed: bool
    timed_out: bool
    output: str


def run_tests(project_dir: str | Path) -> TestRun:
    """Run pytest on a project folder inside a container with no network."""
    project = Path(project_dir).resolve()
    command = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", MEMORY_LIMIT,
        "--cpus", "1",
        "--pids-limit", "128",
        "-v", f"{project}:/work:ro",
        IMAGE,
        "timeout", str(TEST_TIMEOUT_SECONDS),
        "python", "-m", "pytest", "-q", "-p", "no:cacheprovider",
    ]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TEST_TIMEOUT_SECONDS + 30,
        )
    except subprocess.TimeoutExpired:
        return TestRun(passed=False, timed_out=True, output="Docker did not respond in time.")

    output = (result.stdout + result.stderr)[-MAX_OUTPUT_CHARS:]
    return TestRun(
        passed=result.returncode == 0,
        timed_out=result.returncode == 124,
        output=output,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_dir")
    args = parser.parse_args()
    run = run_tests(args.project_dir)
    print(run.output)
    print(f"passed={run.passed} timed_out={run.timed_out}")


if __name__ == "__main__":
    main()
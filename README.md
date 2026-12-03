# Code Repair Agent

An agent that takes a Python project with a failing test, asks Gemini for a fix, shows you the change, and applies it only after you approve. It then runs the tests again to check the fix.

It is built with LangGraph, runs every test in a locked-down Docker sandbox, and has a small FastAPI service and a Streamlit page for the approval step. It also runs on AWS EC2.

## What it does

1. Copies the project to a work folder, so your original files are never touched.
2. Runs the tests in a Docker sandbox (no network, 256 MB memory, 1 CPU, 30 second limit).
3. Finds the files most likely to contain the bug (from the failing test names, the traceback and the issue text).
4. Asks Gemini for one patch (file, new content, short explanation).
5. Pauses and shows a diff. Nothing changes until you click **Approve**.
6. Applies the patch, runs the tests again. If they still fail, it tries again, up to 3 attempts, and tells Gemini what it already tried.

The agent refuses to edit test files or files outside the project.

## Screenshots

Proposed fix, waiting for approval:

![Approval page with the diff](docs/approval-diff.png)

After approval, the tests pass:

![Approved and fixed](docs/approved-fixed.png)

After Reject, nothing is applied:

![Rejected](docs/rejected.png)

Running on EC2, and the saved record in S3:

![Running on EC2](docs/aws-page-fixed.png)
![Record saved in S3](docs/aws-s3-record.png)

## How it was tested

There are 30 small repos with a seeded bug in each:

- `benchmark/repos`: 20 repos with a clear bug.
- `benchmark/hard_repos`: 10 repos where the bug is less obvious (for example a copy that shares state, or a rule the visible test does not cover).

Each repo has **visible tests** (the agent sees these fail) and **hidden tests** (the agent never sees them). A repair counts as **fixed** only if both pass. This matters because a patch can make the visible test pass by special-casing it, without fixing the real bug.

Outcomes:

- `fixed`: visible and hidden tests pass
- `visible_only`: visible tests pass, hidden tests fail
- `unfixed`: visible tests still fail
- `error`: API or sandbox problem (none happened in the runs below)

All runs use `gemini-3.5-flash-lite`.

## Results

### LangGraph agent alone (3 runs)

| Run | Fixed (of 30) | visible_only | unfixed |
|---|---|---|---|
| 1 | 26 | 4 | 0 |
| 2 | 24 | 6 | 0 |
| 3 | 25 | 4 | 1 |
| **Average** | **25.0** | **4.7** | **0.3** |

By set (fixed, runs 1/2/3): easy set 19 / 18 / 18 of 20, hard set 7 / 6 / 7 of 10.

Average time is about 4.2 seconds per repo, with about 1.1 Gemini requests per repo.

Three hard repos (`h01_new_items`, `h05_scheduler`, `h07_rate_limiter`) ended as `visible_only` in all three runs. In each of them, the visible test passes after the patch, but the hidden tests check behavior the visible test does not show. So the agent fixes what the failing test points at, and misses related behavior.

### CrewAI crew, compared (1 run)

I also built a CrewAI version with three agents (Locator, Fixer, Reviewer) that only writes the patch. I wrote the decision rule before building it (`results/crewai_decision_rule.md`): it counts as helping only if its average is at least 2 repos higher than the LangGraph-only average, and its visible_only count is lower.

| Setup | Runs | Fixed (of 30) | visible_only | Time per repo | LLM calls per repo |
|---|---|---|---|---|---|
| LangGraph only | 3 | 25.0 average | 4.7 average | about 4.2 s | about 1.1 |
| CrewAI crew | 1 | 25 | 5 | about 52 s | about 25 (CrewAI's own counter) |

**Result: the crew did not help.** It needed an average of at least 27 and it fixed 25, which is inside the 24 to 26 range the plain agent gets from run to run. Its visible_only count (5) was not lower. It was also about 12 times slower.

Limits of this comparison:

- Only one CrewAI run was completed. The rule asked for 3. The Gemini free tier allows 500 requests per day per model, and the crew's extra calls used the day's quota. I stopped instead of working around the limit.
- The crew's request count comes from CrewAI's own counter. It likely counts more than the real requests Google received, so treat it as an upper estimate. The time difference is measured directly.

Because of this result, the crew stays behind an off-by-default switch (`--crew`).

## Human approval and the API

- `src/api.py` is a FastAPI service: `POST /repairs` starts a repair, `GET /repairs/{id}` shows its state and the diff, `POST /repairs/{id}/decision` approves or rejects.
- `ui/streamlit_app.py` is the approval page that calls the API.
- The approval pause uses LangGraph's `interrupt()` and a checkpointer.
- Sessions are kept in memory, so it is meant for one user at a time. A restart loses open sessions.
- If Gemini's quota is used up, the page shows a clear message instead of a server error.

## Deployment on AWS

The app runs on one EC2 instance (Ubuntu), as two systemd services. The files are in `deploy/`.

- Docker is needed for the sandbox, so the app runs directly on the instance, not inside a container.
- The Gemini key is stored in AWS Systems Manager Parameter Store (SecureString). The instance reads it through an IAM role, so no key is in the code or in a file.
- The role can only read that one parameter and write to one S3 path.
- Each finished repair is saved as a small JSON record in an S3 bucket.
- No web port is open. Only SSH is open, from one IP address. The page is reached through an SSH tunnel.
- The instance is stopped when not in use.

## Limits

- The 30 repos are small and the bugs were seeded by me. They show how the agent behaves on this kind of task, not on real-world codebases.
- The hidden tests were written by me, too. "Fixed" means the tests pass, not that the fix is correct for every input.
- One model was tested (`gemini-3.5-flash-lite`). Results can change with another model.
- The numbers come from 3 runs of a model that is not deterministic, so expect about 1 to 2 repos of variation.
- Free-tier limits (15 requests per minute, 500 per day per model) restrict how much can be run.
- The service is single-user with in-memory sessions, and has no login.

## Run locally

Needs Python 3.12 and Docker.

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Build the sandbox image with the same `docker build` command used in `deploy/setup_ec2.sh`.

Set the key in your shell only (never in a file):

```powershell
$env:GEMINI_API_KEY = "your key"
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
```

Run the tests:

```powershell
pytest
```

Start the service and the page in two windows:

```powershell
uvicorn src.api:app --port 8000
streamlit run ui\streamlit_app.py
```

Run the benchmark:

```powershell
python -m src.benchmark --label my_run
python -m src.benchmark --label my_hard_run --repos-dir benchmark\hard_repos
```

Results are written to `results/` as `.json` and `.md`.

## Project layout

```
src/            agent graph, sandbox, locator, patcher, API, storage
ui/             Streamlit approval page
benchmark/      seeded-bug repos and the scripts that make them
results/        benchmark outputs and the CrewAI decision rule
deploy/         EC2 setup script and systemd services
tests/          unit tests (Gemini is replaced by a fake)
docs/           screenshots
```
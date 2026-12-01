import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.sessions import RepairSession
from src.aws_secrets import load_gemini_key
from src.sessions import RepairSession
from src.storage import make_record, save_record

load_gemini_key()

REPO_FOLDERS = [Path("benchmark") / "repos", Path("benchmark") / "hard_repos"]
SESSIONS: dict[str, RepairSession] = {}
SAVED: set[str] = set()

app = FastAPI(title="Code repair agent")


class StartRequest(BaseModel):
    repo: str
    use_crew: bool = False


class Decision(BaseModel):
    approve: bool


def list_repos() -> list[str]:
    names = []
    for folder in REPO_FOLDERS:
        if folder.is_dir():
            names += [path.name for path in folder.iterdir() if path.is_dir()]
    return sorted(names)


def find_repo(name: str) -> Path | None:
    if name != Path(name).name:
        return None
    for folder in REPO_FOLDERS:
        if (folder / name).is_dir():
            return folder / name
    return None


def describe(error: BaseException) -> str:
    """A short message for the page. Quota problems are named plainly."""
    text = f"{type(error).__name__}: {str(error)}"
    if "RESOURCE_EXHAUSTED" in text or "429" in text:
        return "The Gemini quota is used up (per minute or per day). Try again later."
    return text[:300]


def save_if_finished(session: RepairSession) -> dict:
    """Return the session view. A finished repair is saved once (to S3 on the server)."""
    view = session.view()
    if view["status"] != "waiting_for_approval" and session.id not in SAVED:
        try:
            save_record(make_record(view, session.repo_name, session.use_crew))
            SAVED.add(session.id)
        except Exception:
            logging.exception("could not save the repair record")
    return view


def get_session(repair_id: str) -> RepairSession:
    if repair_id not in SESSIONS:
        raise HTTPException(status_code=404, detail="unknown repair id")
    return SESSIONS[repair_id]


@app.get("/health")
def health() -> dict:
    return {"ok": True}



@app.get("/repos")
def repos() -> list[str]:
    return list_repos()


@app.post("/repairs")
def start_repair(request: StartRequest) -> dict:
    repo = find_repo(request.repo)
    if repo is None:
        raise HTTPException(status_code=404, detail="unknown repo")
    try:
        session = RepairSession(repo, use_crew=request.use_crew)
    except (Exception, SystemExit) as error:
        raise HTTPException(status_code=502, detail=describe(error))
    
    SESSIONS[session.id] = session
    return save_if_finished(session)


@app.get("/repairs/{repair_id}")
def read_repair(repair_id: str) -> dict:
    return get_session(repair_id).view()



@app.post("/repairs/{repair_id}/decision")
def decide(repair_id: str, decision: Decision) -> dict:
    session = get_session(repair_id)
    if not session.waiting:
        raise HTTPException(status_code=409, detail="this repair is not waiting for a decision")
    try:
        session.decide(decision.approve)
    except (Exception, SystemExit) as error:
        raise HTTPException(status_code=502, detail=describe(error))
    return save_if_finished(session)

    





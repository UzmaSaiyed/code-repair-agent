import json
import os
from datetime import datetime, timezone
from pathlib import Path

from src.patcher import DEFAULT_MODEL


def make_record(view: dict, repo: str, use_crew: bool) -> dict:
    """A short summary of one finished repair."""
    return {
        "id": view["id"],
        "repo": repo,
        "status": view["status"],
        "attempts": view["attempt"],
        "llm_requests": view["llm_requests"],
        "used_crew": use_crew,
        "explanations": [item["explanation"] for item in view["history"]],
        "model": os.environ.get("GEMINI_MODEL", DEFAULT_MODEL),
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }


def save_record(record: dict, client=None) -> str:
    """Save to S3 when RESULTS_BUCKET is set, otherwise to outputs/records/."""
    name = f"{record['id']}.json"
    body = json.dumps(record, indent=2)
    bucket = os.environ.get("RESULTS_BUCKET")
    if bucket:
        if client is None:
            import boto3

            client = boto3.client("s3")
        key = f"records/{name}"
        client.put_object(Bucket=bucket, Key=key, Body=body.encode("utf-8"), ContentType="application/json")
        return f"s3://{bucket}/{key}"
    folder = Path("outputs") / "records"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(body, encoding="utf-8")
    return str(path)
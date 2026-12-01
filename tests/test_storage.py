import json

import src.aws_secrets as secrets_module
import src.storage as storage

VIEW = {
    "id": "abc123", "status": "fixed", "attempt": 1, "llm_requests": 1,
    "history": [{"explanation": "divide by 100", "result": "ok"}],
}


class FakeS3:
    def __init__(self):
        self.calls = []

    def put_object(self, **kwargs):
        self.calls.append(kwargs)


class FakeSsm:
    def get_parameter(self, Name, WithDecryption):
        assert WithDecryption is True
        return {"Parameter": {"Value": f"value-of-{Name}"}}


def test_record_keeps_the_useful_fields():
    record = storage.make_record(VIEW, "01_pricing", False)
    assert record["repo"] == "01_pricing"
    assert record["explanations"] == ["divide by 100"]
    assert record["status"] == "fixed"


def test_record_goes_to_s3_when_a_bucket_is_set(monkeypatch):
    monkeypatch.setenv("RESULTS_BUCKET", "my-bucket")
    client = FakeS3()
    where = storage.save_record(storage.make_record(VIEW, "01_pricing", False), client)
    assert where == "s3://my-bucket/records/abc123.json"
    assert client.calls[0]["Bucket"] == "my-bucket"
    assert json.loads(client.calls[0]["Body"])["id"] == "abc123"


def test_record_goes_to_a_local_file_without_a_bucket(tmp_path, monkeypatch):
    monkeypatch.delenv("RESULTS_BUCKET", raising=False)
    monkeypatch.chdir(tmp_path)
    where = storage.save_record(storage.make_record(VIEW, "01_pricing", False))
    assert json.loads((tmp_path / where).read_text(encoding="utf-8"))["repo"] == "01_pricing"


def test_key_is_read_from_parameter_store_only_when_needed(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_KEY_PARAMETER", "/app/key")
    secrets_module.load_gemini_key(FakeSsm())
    import os

    assert os.environ["GEMINI_API_KEY"] == "value-of-/app/key"


def test_an_existing_key_is_not_replaced(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "from-the-shell")
    monkeypatch.setenv("GEMINI_KEY_PARAMETER", "/app/key")
    secrets_module.load_gemini_key(FakeSsm())
    import os

    assert os.environ["GEMINI_API_KEY"] == "from-the-shell"
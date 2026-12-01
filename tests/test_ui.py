from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "ui" / "streamlit_app.py")

WAITING = {
    "id": "abc", "status": "waiting_for_approval", "attempt": 1, "llm_requests": 1, "history": [],
    "patch": {"file": "pricing.py", "new_content": "x", "explanation": "divide by 100"},
    "diff": "-bug\n+fixed",
}


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


def test_page_shows_the_patch_and_approval_buttons(monkeypatch):
    import httpx

    def fake_request(method, url, **kwargs):
        return FakeResponse(["demo"] if url.endswith("/repos") else WAITING)

    monkeypatch.setattr(httpx, "request", fake_request)
    app = AppTest.from_file(APP).run(timeout=30)
    app.button[0].click().run(timeout=30)
    assert not app.exception
    assert "waiting_for_approval" in app.markdown[0].value
    assert [button.label for button in app.button] == ["Start repair", "Approve and run tests", "Reject"]
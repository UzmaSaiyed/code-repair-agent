import os

import httpx
import streamlit as st

API = os.environ.get("API_URL", "http://localhost:8000")

st.title("Code repair agent")

def call(method: str, path: str, **kwargs):
    response = httpx.request(method, f"{API}{path}", timeout=300, **kwargs)
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        st.error(f"The service returned an error: {detail}")
        st.stop()
    return response.json()

try:
    repos = call("GET", "/repos")
except httpx.HTTPError:
    st.error(f"Cannot reach the API at {API}. Start it first.")
    st.stop()

repo = st.selectbox("Repo with a failing test", repos)
use_crew = os.environ.get("ENABLE_CREW", "1") == "1" and st.checkbox("Use the CrewAI crew (slow)")

if st.button("Start repair"):
    st.session_state["repair"] = call("POST", "/repairs", json={"repo": repo, "use_crew": use_crew})

repair = st.session_state.get("repair")
if repair:
    st.write(f"Status: **{repair['status']}** | attempt {repair['attempt']} | LLM requests {repair['llm_requests']}")
    if repair["status"] == "waiting_for_approval":
        st.write(repair["patch"]["explanation"])
        st.code(repair["diff"], language="diff")
        approve_col, reject_col = st.columns(2)
        decision = None
        if approve_col.button("Approve and run tests"):
            decision = True
        if reject_col.button("Reject"):
            decision = False
        if decision is not None:
            st.session_state["repair"] = call("POST", f"/repairs/{repair['id']}/decision", json={"approve": decision})
            st.rerun()
    elif repair["status"] == "fixed":
        st.success("Tests pass after the approved patch.")
    elif repair["status"] == "failed":
        st.error("No patch made the tests pass within the attempt limit.")
    elif repair["status"] == "rejected_by_user":
        st.warning("Patch rejected. Nothing was applied.")
    for number, item in enumerate(repair["history"], start=1):
        st.caption(f"Attempt {number}: {item['explanation']}")
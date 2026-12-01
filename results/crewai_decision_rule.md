# CrewAI decision rule

Written before the CrewAI crew was built or run.

- Both repo sets (30 repos) are run 3 times for each setup, with the same model.
- Measure: number of repos fixed (visible and hidden tests pass), averaged over the 3 runs.
- CrewAI counts as helping if its average is at least 2 repos higher than the
  LangGraph-only average and its average visible_only count is lower.
- LLM calls and time per repo are reported for both setups.
- If CrewAI does not meet this, the README says so and the crew stays behind an
  off-by-default switch.
# Benchmark: hard_langgraph_only

Model: gemini-3.5-flash-lite. Repos: 10.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 7 |
| visible_only (visible pass, hidden fail) | 3 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 1.0. Average time per repo: 3.8 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| h01_new_items | visible_only | 1 | 8.7 |
| h02_stay_cost | fixed | 1 | 3.4 |
| h03_word_wrap | fixed | 1 | 3.2 |
| h04_interest | fixed | 1 | 3.2 |
| h05_scheduler | visible_only | 1 | 3.3 |
| h06_settings_parser | fixed | 1 | 3.1 |
| h07_rate_limiter | visible_only | 1 | 3.1 |
| h08_stale_user | fixed | 1 | 3.2 |
| h09_split_bill | fixed | 1 | 3.4 |
| h10_profile_copy | fixed | 1 | 3.4 |

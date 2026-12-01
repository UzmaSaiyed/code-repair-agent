# Benchmark: hard_langgraph_only_r2

Model: gemini-3.5-flash-lite. Repos: 10.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 6 |
| visible_only (visible pass, hidden fail) | 4 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 1.2. Average time per repo: 4.7 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| h01_new_items | visible_only | 1 | 3.8 |
| h02_stay_cost | fixed | 1 | 3.8 |
| h03_word_wrap | visible_only | 1 | 3.6 |
| h04_interest | fixed | 1 | 3.9 |
| h05_scheduler | visible_only | 3 | 10.8 |
| h06_settings_parser | fixed | 1 | 4.2 |
| h07_rate_limiter | visible_only | 1 | 4.1 |
| h08_stale_user | fixed | 1 | 4.4 |
| h09_split_bill | fixed | 1 | 4.2 |
| h10_profile_copy | fixed | 1 | 4.0 |

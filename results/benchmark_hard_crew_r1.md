# Benchmark: hard_crew_r1

Model: gemini-3.5-flash-lite. Repos: 10.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 7 |
| visible_only (visible pass, hidden fail) | 3 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 25.8. Average time per repo: 57.9 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| h01_new_items | visible_only | 15 | 20.7 |
| h02_stay_cost | fixed | 27 | 76.7 |
| h03_word_wrap | fixed | 30 | 75.9 |
| h04_interest | fixed | 27 | 73.8 |
| h05_scheduler | visible_only | 27 | 73.5 |
| h06_settings_parser | fixed | 21 | 10.7 |
| h07_rate_limiter | visible_only | 24 | 12.4 |
| h08_stale_user | fixed | 33 | 84.3 |
| h09_split_bill | fixed | 27 | 74.9 |
| h10_profile_copy | fixed | 27 | 76.3 |

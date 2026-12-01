# Benchmark: langgraph_only_r2

Model: gemini-3.5-flash-lite. Repos: 20.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 18 |
| visible_only (visible pass, hidden fail) | 2 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 1.05. Average time per repo: 4.0 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| 01_pricing | fixed | 1 | 3.5 |
| 02_inventory | fixed | 1 | 3.6 |
| 03_grades | fixed | 1 | 3.7 |
| 04_slug | fixed | 1 | 3.6 |
| 05_pagination | fixed | 1 | 3.6 |
| 06_leap_year | fixed | 1 | 3.5 |
| 07_queue | fixed | 1 | 3.8 |
| 08_word_count | fixed | 1 | 3.3 |
| 09_cart_total | fixed | 1 | 3.2 |
| 10_temperature | fixed | 1 | 3.4 |
| 11_email_check | visible_only | 1 | 6.4 |
| 12_merge_intervals | fixed | 1 | 3.7 |
| 13_moving_average | fixed | 1 | 3.4 |
| 14_settings | fixed | 1 | 3.6 |
| 15_roman | fixed | 1 | 4.2 |
| 16_lru_cache | fixed | 1 | 4.2 |
| 17_title_case | fixed | 2 | 7.4 |
| 18_csv_line | visible_only | 1 | 4.3 |
| 19_transfer | fixed | 1 | 4.1 |
| 20_grid_neighbors | fixed | 1 | 3.6 |

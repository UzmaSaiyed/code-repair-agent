# Benchmark: langgraph_only

Model: gemini-3.5-flash-lite. Repos: 20.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 19 |
| visible_only (visible pass, hidden fail) | 1 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 1.0. Average time per repo: 4.3 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| 01_pricing | fixed | 1 | 9.2 |
| 02_inventory | fixed | 1 | 5.8 |
| 03_grades | fixed | 1 | 3.9 |
| 04_slug | fixed | 1 | 3.9 |
| 05_pagination | fixed | 1 | 3.5 |
| 06_leap_year | fixed | 1 | 3.9 |
| 07_queue | fixed | 1 | 3.7 |
| 08_word_count | fixed | 1 | 3.9 |
| 09_cart_total | fixed | 1 | 3.7 |
| 10_temperature | fixed | 1 | 3.4 |
| 11_email_check | visible_only | 1 | 3.6 |
| 12_merge_intervals | fixed | 1 | 3.7 |
| 13_moving_average | fixed | 1 | 4.0 |
| 14_settings | fixed | 1 | 4.2 |
| 15_roman | fixed | 1 | 3.9 |
| 16_lru_cache | fixed | 1 | 3.8 |
| 17_title_case | fixed | 1 | 3.5 |
| 18_csv_line | fixed | 1 | 3.8 |
| 19_transfer | fixed | 1 | 3.6 |
| 20_grid_neighbors | fixed | 1 | 7.3 |

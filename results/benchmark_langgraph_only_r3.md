# Benchmark: langgraph_only_r3

Model: gemini-3.5-flash-lite. Repos: 20.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 18 |
| visible_only (visible pass, hidden fail) | 1 |
| unfixed (visible tests still fail) | 1 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 1.1. Average time per repo: 4.3 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| 01_pricing | fixed | 1 | 4.5 |
| 02_inventory | fixed | 1 | 5.6 |
| 03_grades | fixed | 1 | 4.0 |
| 04_slug | fixed | 1 | 4.0 |
| 05_pagination | fixed | 1 | 3.7 |
| 06_leap_year | fixed | 1 | 3.7 |
| 07_queue | fixed | 1 | 3.4 |
| 08_word_count | fixed | 1 | 3.5 |
| 09_cart_total | fixed | 1 | 4.0 |
| 10_temperature | fixed | 1 | 3.7 |
| 11_email_check | fixed | 1 | 4.1 |
| 12_merge_intervals | fixed | 1 | 4.1 |
| 13_moving_average | fixed | 1 | 3.9 |
| 14_settings | fixed | 1 | 3.9 |
| 15_roman | fixed | 1 | 4.3 |
| 16_lru_cache | fixed | 1 | 4.4 |
| 17_title_case | unfixed | 3 | 10.0 |
| 18_csv_line | visible_only | 1 | 4.0 |
| 19_transfer | fixed | 1 | 4.0 |
| 20_grid_neighbors | fixed | 1 | 3.9 |

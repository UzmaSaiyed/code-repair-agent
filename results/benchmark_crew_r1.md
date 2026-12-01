# Benchmark: crew_r1

Model: gemini-3.5-flash-lite. Repos: 20.

| Outcome | Repos |
|---|---|
| fixed (visible and hidden tests pass) | 18 |
| visible_only (visible pass, hidden fail) | 2 |
| unfixed (visible tests still fail) | 0 |
| error (API or sandbox problem, rerun) | 0 |

Average LLM calls per repo: 24.45. Average time per repo: 49.5 s.

| Repo | Outcome | LLM calls | Seconds |
|---|---|---|---|
| 01_pricing | fixed | 21 | 21.5 |
| 02_inventory | fixed | 24 | 15.1 |
| 03_grades | fixed | 30 | 75.2 |
| 04_slug | fixed | 27 | 77.6 |
| 05_pagination | fixed | 27 | 78.1 |
| 06_leap_year | fixed | 18 | 13.2 |
| 07_queue | fixed | 21 | 12.9 |
| 08_word_count | fixed | 27 | 80.3 |
| 09_cart_total | fixed | 30 | 79.0 |
| 10_temperature | fixed | 27 | 77.0 |
| 11_email_check | visible_only | 27 | 76.2 |
| 12_merge_intervals | fixed | 18 | 11.9 |
| 13_moving_average | fixed | 27 | 77.6 |
| 14_settings | fixed | 27 | 78.4 |
| 15_roman | fixed | 24 | 14.5 |
| 16_lru_cache | fixed | 18 | 13.8 |
| 17_title_case | visible_only | 24 | 18.8 |
| 18_csv_line | fixed | 30 | 79.7 |
| 19_transfer | fixed | 15 | 11.4 |
| 20_grid_neighbors | fixed | 27 | 77.4 |

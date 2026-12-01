def neighbors(row: int, col: int, rows: int, cols: int) -> list[tuple[int, int]]:
    found = []
    for step_row, step_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        new_row, new_col = row + step_row, col + step_col
        if 0 <= new_row <= rows and 0 <= new_col <= cols:
            found.append((new_row, new_col))
    return sorted(found)

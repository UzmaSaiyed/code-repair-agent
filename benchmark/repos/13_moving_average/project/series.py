def moving_average(values: list[float], window: int) -> list[float]:
    result = []
    for start in range(len(values) - window):
        chunk = values[start:start + window]
        result.append(sum(chunk) / window)
    return result

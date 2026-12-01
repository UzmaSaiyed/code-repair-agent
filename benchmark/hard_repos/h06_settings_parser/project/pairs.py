def parse_pairs(text: str) -> dict[str, str]:
    result = {}
    for part in text.split(";"):
        if not part.strip():
            continue
        key, value = part.split("=")
        result[key.strip()] = value.strip()
    return result

def wrap(text: str, width: int) -> list[str]:
    lines = []
    current = ""
    for word in text.split():
        if len(current) + len(word) > width:
            lines.append(current)
            current = word
        else:
            current = (current + " " + word).strip()
    if current:
        lines.append(current)
    return lines

from events import overlaps


def can_book(existing: list[tuple[int, int]], new: tuple[int, int]) -> bool:
    return not any(overlaps(event, new) for event in existing)


def first_free_slot(existing, length, day_start=9, day_end=17):
    start = day_start
    for event_start, event_end in sorted(existing, key=lambda event: event[1]):
        if event_start - start >= length:
            return start
        start = max(start, event_end)
    return start if day_end - start >= length else None

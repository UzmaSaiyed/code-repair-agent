def split_cents(total_cents: int, people: int) -> list[int]:
    share = round(total_cents / people)
    return [share] * people

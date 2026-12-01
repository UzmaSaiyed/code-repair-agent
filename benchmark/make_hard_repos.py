"""Writes 10 harder seeded-bug repos into benchmark/hard_repos."""
import json
from pathlib import Path

ROOT = Path(__file__).parent / "hard_repos"

REPOS = {
    "h01_new_items": {
        "issue": "Items in the catalog end up with a growing list of 'new' tags.",
        "files": {
            "items.py": '''def new_item(name: str, tags: list = []) -> dict:
    tags.append("new")
    return {"name": name, "tags": tags}
''',
            "catalog.py": '''from items import new_item


def build_catalog(names: list[str]) -> list[dict]:
    return [new_item(name) for name in names]
''',
        },
        "tests": {
            "test_catalog.py": '''from catalog import build_catalog


def test_one_item():
    assert build_catalog(["pen"])[0]["tags"] == ["new"]


def test_each_item_has_one_new_tag():
    catalog = build_catalog(["ink", "paper"])
    assert [item["tags"] for item in catalog] == [["new"], ["new"]]
''',
        },
        "hidden": {
            "test_catalog_hidden.py": '''from items import new_item


def test_given_tags_are_kept():
    assert new_item("mug", ["sale"])["tags"] == ["sale", "new"]


def test_given_list_is_not_changed():
    tags = ["sale"]
    new_item("mug", tags)
    assert tags == ["sale"]


def test_calls_do_not_share_tags():
    first = new_item("a")
    second = new_item("b")
    assert first["tags"] == ["new"] and second["tags"] == ["new"]
''',
        },
    },
    "h02_stay_cost": {
        "issue": "Guests who pay a cleaning fee are charged far too much for longer stays.",
        "files": {
            "stay.py": '''from datetime import date


def nights(check_in: str, check_out: str) -> int:
    return (date.fromisoformat(check_out) - date.fromisoformat(check_in)).days
''',
            "billing.py": '''from stay import nights


def stay_total(check_in: str, check_out: str, nightly_rate: float, cleaning_fee: float = 0) -> float:
    return nights(check_in, check_out) * (nightly_rate + cleaning_fee)
''',
        },
        "tests": {
            "test_billing.py": '''from billing import stay_total


def test_no_cleaning_fee():
    assert stay_total("2026-03-01", "2026-03-04", 100) == 300


def test_cleaning_fee_is_charged_once():
    assert stay_total("2026-03-01", "2026-03-04", 100, 20) == 320
''',
        },
        "hidden": {
            "test_billing_hidden.py": '''from billing import stay_total


def test_stay_across_a_month_end():
    assert stay_total("2026-02-27", "2026-03-01", 80, 50) == 210


def test_one_night_with_fee():
    assert stay_total("2026-05-10", "2026-05-11", 90, 30) == 120


def test_long_stay():
    assert stay_total("2026-06-01", "2026-06-11", 10, 5) == 105
''',
        },
    },
    "h03_word_wrap": {
        "issue": "wrap produces lines that are too long, and sometimes an empty first line.",
        "files": {
            "wrapper.py": '''def wrap(text: str, width: int) -> list[str]:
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
''',
        },
        "tests": {
            "test_wrapper.py": '''from wrapper import wrap


def test_space_counts_towards_the_width():
    assert wrap("aaaa bbbb cc", 8) == ["aaaa", "bbbb cc"]


def test_short_text_stays_on_one_line():
    assert wrap("hi there", 20) == ["hi there"]
''',
        },
        "hidden": {
            "test_wrapper_hidden.py": '''from wrapper import wrap


def test_word_longer_than_the_width():
    assert wrap("extraordinary day", 5) == ["extraordinary", "day"]


def test_empty_text():
    assert wrap("", 5) == []


def test_exact_fit():
    assert wrap("ab cd ef", 5) == ["ab cd", "ef"]
''',
        },
    },
    "h04_interest": {
        "issue": "Projected balances for deposits kept more than one year are lower than expected.",
        "files": {
            "interest.py": '''def compound(balance: float, rate_percent: float, years: int) -> float:
    principal = balance
    for _ in range(years):
        balance += principal * rate_percent / 100
    return balance
''',
            "statement.py": '''from interest import compound


def projected_balance(balance: float, rate_percent: float, years: int) -> float:
    return round(compound(balance, rate_percent, years), 2)
''',
        },
        "tests": {
            "test_statement.py": '''from statement import projected_balance


def test_one_year():
    assert projected_balance(1000, 10, 1) == 1100.0


def test_two_years():
    assert projected_balance(1000, 10, 2) == 1210.0
''',
        },
        "hidden": {
            "test_statement_hidden.py": '''from statement import projected_balance


def test_three_years():
    assert projected_balance(1000, 10, 3) == 1331.0


def test_zero_years():
    assert projected_balance(100, 5, 0) == 100.0


def test_zero_rate():
    assert projected_balance(200, 0, 5) == 200.0
''',
        },
    },
    "h05_scheduler": {
        "issue": "Back-to-back meetings are rejected as conflicts.",
        "files": {
            "events.py": '''def overlaps(first: tuple[int, int], second: tuple[int, int]) -> bool:
    return first[0] <= second[1] and second[0] <= first[1]
''',
            "scheduler.py": '''from events import overlaps


def can_book(existing: list[tuple[int, int]], new: tuple[int, int]) -> bool:
    return not any(overlaps(event, new) for event in existing)


def first_free_slot(existing, length, day_start=9, day_end=17):
    start = day_start
    for event_start, event_end in sorted(existing, key=lambda event: event[1]):
        if event_start - start >= length:
            return start
        start = max(start, event_end)
    return start if day_end - start >= length else None
''',
        },
        "tests": {
            "test_scheduler.py": '''from scheduler import can_book, first_free_slot


def test_back_to_back_is_allowed():
    assert can_book([(9, 10)], (10, 11))


def test_real_overlap_is_refused():
    assert not can_book([(9, 11)], (10, 12))


def test_free_slot_between_meetings():
    assert first_free_slot([(9, 10), (12, 13)], 2) == 10
''',
        },
        "hidden": {
            "test_scheduler_hidden.py": '''from scheduler import can_book, first_free_slot


def test_long_meeting_hides_a_short_one():
    assert first_free_slot([(9, 17), (10, 11)], 1) is None


def test_unsorted_meetings():
    assert first_free_slot([(11, 12), (9, 10)], 1) == 10


def test_before_the_first_meeting():
    assert first_free_slot([(12, 13)], 2) == 9


def test_back_to_back_on_the_other_side():
    assert can_book([(10, 11)], (9, 10))
''',
        },
    },
    "h06_settings_parser": {
        "issue": "Parsing a setting whose value contains an equals sign crashes.",
        "files": {
            "pairs.py": '''def parse_pairs(text: str) -> dict[str, str]:
    result = {}
    for part in text.split(";"):
        if not part.strip():
            continue
        key, value = part.split("=")
        result[key.strip()] = value.strip()
    return result
''',
        },
        "tests": {
            "test_pairs.py": '''from pairs import parse_pairs


def test_simple_pairs():
    assert parse_pairs("a=1;b=2") == {"a": "1", "b": "2"}


def test_value_with_equals_sign():
    assert parse_pairs("url=http://x.com?q=1") == {"url": "http://x.com?q=1"}
''',
        },
        "hidden": {
            "test_pairs_hidden.py": '''from pairs import parse_pairs


def test_empty_value():
    assert parse_pairs("k=;z=1") == {"k": "", "z": "1"}


def test_trailing_separator_and_spaces():
    assert parse_pairs(" a = 1 ; b = x=y ;") == {"a": "1", "b": "x=y"}
''',
        },
    },
    "h07_rate_limiter": {
        "issue": "The limiter lets through one more call than the limit.",
        "files": {
            "limiter.py": '''class RateLimiter:
    def __init__(self, limit: int, window: float):
        self.limit = limit
        self.window = window
        self.calls = []

    def allow(self, now: float) -> bool:
        self.calls = [t for t in self.calls if now - t <= self.window]
        if len(self.calls) > self.limit:
            return False
        self.calls.append(now)
        return True
''',
        },
        "tests": {
            "test_limiter.py": '''from limiter import RateLimiter


def test_third_call_is_refused():
    limiter = RateLimiter(2, 10)
    assert [limiter.allow(0), limiter.allow(1), limiter.allow(2)] == [True, True, False]


def test_calls_are_allowed_again_later():
    limiter = RateLimiter(2, 10)
    limiter.allow(0)
    limiter.allow(1)
    assert limiter.allow(25)
''',
        },
        "hidden": {
            "test_limiter_hidden.py": '''from limiter import RateLimiter


def test_call_exactly_one_window_ago_has_expired():
    limiter = RateLimiter(1, 10)
    assert limiter.allow(0)
    assert limiter.allow(10)


def test_call_just_inside_the_window_still_counts():
    limiter = RateLimiter(1, 10)
    assert limiter.allow(0)
    assert not limiter.allow(9.5)


def test_refused_calls_are_not_counted():
    limiter = RateLimiter(1, 10)
    limiter.allow(0)
    limiter.allow(1)
    assert limiter.allow(10)
''',
        },
    },
    "h08_stale_user": {
        "issue": "After a user is renamed, the old name is still shown until the program restarts.",
        "files": {
            "store.py": '''USERS = {1: {"name": "Asha"}, 2: {"name": "Ravi"}, 3: {"name": "Meera"}}


def load_user(user_id: int) -> dict:
    return dict(USERS[user_id])


def save_user(user_id: int, data: dict) -> None:
    USERS[user_id] = dict(data)
''',
            "service.py": '''from store import load_user, save_user

_cache = {}


def get_user(user_id: int) -> dict:
    if user_id not in _cache:
        _cache[user_id] = load_user(user_id)
    return _cache[user_id]


def rename_user(user_id: int, name: str) -> None:
    user = dict(load_user(user_id))
    user["name"] = name
    save_user(user_id, user)
''',
        },
        "tests": {
            "test_service.py": '''from service import get_user, rename_user


def test_rename_is_visible():
    assert get_user(1)["name"] == "Asha"
    rename_user(1, "Asia")
    assert get_user(1)["name"] == "Asia"
''',
        },
        "hidden": {
            "test_service_hidden.py": '''from service import get_user, rename_user
from store import load_user


def test_rename_twice():
    assert get_user(2)["name"] == "Ravi"
    rename_user(2, "Rahul")
    rename_user(2, "Rohan")
    assert get_user(2)["name"] == "Rohan"
    assert load_user(2)["name"] == "Rohan"


def test_rename_without_reading_first():
    rename_user(3, "Maya")
    assert get_user(3)["name"] == "Maya"
''',
        },
    },
    "h09_split_bill": {
        "issue": "The split amounts do not add up to the bill total.",
        "files": {
            "bill.py": '''def split_cents(total_cents: int, people: int) -> list[int]:
    share = round(total_cents / people)
    return [share] * people
''',
        },
        "tests": {
            "test_bill.py": '''from bill import split_cents


def test_even_split():
    assert split_cents(90, 3) == [30, 30, 30]


def test_extra_cent_goes_to_the_first_people():
    assert split_cents(100, 3) == [34, 33, 33]
''',
        },
        "hidden": {
            "test_bill_hidden.py": '''from bill import split_cents


def test_five_cents_two_people():
    assert split_cents(5, 2) == [3, 2]


def test_fewer_cents_than_people():
    assert split_cents(1, 3) == [1, 0, 0]


def test_total_is_always_kept():
    for total in range(0, 60):
        for people in range(1, 8):
            assert sum(split_cents(total, people)) == total
''',
        },
    },
    "h10_profile_copy": {
        "issue": "Changing the theme on the new profile also changes the original profile.",
        "files": {
            "accounts.py": '''def clone_profile(profile: dict) -> dict:
    return profile.copy()
''',
            "editor.py": '''from accounts import clone_profile


def with_theme(profile: dict, theme: str) -> dict:
    updated = clone_profile(profile)
    updated["prefs"]["theme"] = theme
    return updated


def with_favorite(profile: dict, name: str) -> dict:
    updated = clone_profile(profile)
    updated["prefs"]["favorites"].append(name)
    return updated
''',
        },
        "tests": {
            "test_editor.py": '''from editor import with_theme


def test_new_profile_has_the_new_theme():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": []}}
    assert with_theme(original, "dark")["prefs"]["theme"] == "dark"


def test_original_profile_is_unchanged():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": []}}
    with_theme(original, "dark")
    assert original["prefs"]["theme"] == "light"
''',
        },
        "hidden": {
            "test_editor_hidden.py": '''from editor import with_favorite


def test_favorites_of_the_original_are_unchanged():
    original = {"name": "asha", "prefs": {"theme": "light", "favorites": ["x"]}}
    updated = with_favorite(original, "y")
    assert updated["prefs"]["favorites"] == ["x", "y"]
    assert original["prefs"]["favorites"] == ["x"]
''',
        },
    },
}


def write_all() -> None:
    for name, spec in REPOS.items():
        repo = ROOT / name
        folders = (
            ("project", spec["files"]),
            ("project/tests", spec["tests"]),
            ("hidden_tests", spec["hidden"]),
        )
        for folder, files in folders:
            (repo / folder).mkdir(parents=True, exist_ok=True)
            for filename, text in files.items():
                (repo / folder / filename).write_text(text, encoding="utf-8", newline="\n")
        meta = json.dumps({"issue": spec["issue"]})
        (repo / "meta.json").write_text(meta + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(REPOS)} repos to {ROOT}")


if __name__ == "__main__":
    write_all()
"""Writes the seeded-bug repos 04 to 20 into benchmark/repos."""
import json
from pathlib import Path

ROOT = Path(__file__).parent / "repos"

REPOS = {
    "04_slug": {
        "issue": "slugify leaves repeated or leading hyphens. 'Rock & Roll' should give 'rock-roll'.",
        "files": {
            "slug.py": '''import re


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\\s+", "-", text)
    return re.sub(r"[^a-z0-9-]", "", text)
''',
        },
        "tests": {
            "test_slug.py": '''from slug import slugify


def test_simple_title():
    assert slugify("Hello World") == "hello-world"


def test_symbol_between_words():
    assert slugify("Rock & Roll") == "rock-roll"
''',
        },
        "hidden": {
            "test_slug_hidden.py": '''from slug import slugify


def test_dash_between_words():
    assert slugify("a - b") == "a-b"


def test_leading_dash_is_removed():
    assert slugify("- start") == "start"


def test_symbols_inside_a_word():
    assert slugify("C++ tips") == "c-tips"
''',
        },
    },
    "05_pagination": {
        "issue": "paginate returns the wrong items. Page 1 with 3 items per page should start at the first item.",
        "files": {
            "pager.py": '''def paginate(items: list, page: int, per_page: int) -> list:
    start = page * per_page
    return items[start:start + per_page]
''',
        },
        "tests": {
            "test_pager.py": '''from pager import paginate


def test_first_page():
    assert paginate(list(range(10)), 1, 3) == [0, 1, 2]


def test_second_page():
    assert paginate(list(range(10)), 2, 3) == [3, 4, 5]
''',
        },
        "hidden": {
            "test_pager_hidden.py": '''from pager import paginate


def test_last_page_is_partial():
    assert paginate(list(range(10)), 4, 3) == [9]


def test_page_past_the_end_is_empty():
    assert paginate(list(range(10)), 5, 3) == []


def test_page_bigger_than_list():
    assert paginate([1, 2], 1, 10) == [1, 2]
''',
        },
    },
    "06_leap_year": {
        "issue": "days_in_month says February 1900 has 29 days. 1900 was not a leap year.",
        "files": {
            "calendar_utils.py": '''def is_leap_year(year: int) -> bool:
    return year % 4 == 0


def days_in_month(year: int, month: int) -> int:
    if month == 2:
        return 29 if is_leap_year(year) else 28
    return 30 if month in (4, 6, 9, 11) else 31
''',
        },
        "tests": {
            "test_calendar_utils.py": '''from calendar_utils import days_in_month


def test_leap_year_february():
    assert days_in_month(2024, 2) == 29


def test_century_year_is_not_leap():
    assert days_in_month(1900, 2) == 28
''',
        },
        "hidden": {
            "test_calendar_utils_hidden.py": '''from calendar_utils import days_in_month


def test_year_2000_is_leap():
    assert days_in_month(2000, 2) == 29


def test_year_2100_is_not_leap():
    assert days_in_month(2100, 2) == 28


def test_other_months():
    assert days_in_month(2023, 4) == 30
    assert days_in_month(2023, 12) == 31
''',
        },
    },
    "07_queue": {
        "issue": "Queue.dequeue returns the newest item. It should return the oldest item first.",
        "files": {
            "task_queue.py": '''class Queue:
    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        return self.items.pop()

    def peek(self):
        return self.items[0]

    def size(self) -> int:
        return len(self.items)
''',
        },
        "tests": {
            "test_task_queue.py": '''from task_queue import Queue


def test_first_in_first_out():
    queue = Queue()
    queue.enqueue("a")
    queue.enqueue("b")
    assert queue.dequeue() == "a"


def test_size_after_dequeue():
    queue = Queue()
    queue.enqueue(1)
    queue.enqueue(2)
    queue.dequeue()
    assert queue.size() == 1
''',
        },
        "hidden": {
            "test_task_queue_hidden.py": '''from task_queue import Queue


def test_order_of_many_items():
    queue = Queue()
    for number in range(5):
        queue.enqueue(number)
    assert [queue.dequeue() for _ in range(5)] == [0, 1, 2, 3, 4]


def test_peek_matches_next_dequeue():
    queue = Queue()
    queue.enqueue("x")
    queue.enqueue("y")
    assert queue.peek() == queue.dequeue()
''',
        },
    },
    "08_word_count": {
        "issue": "word_count counts 'The' and 'the' as different words.",
        "files": {
            "words.py": '''def word_count(text: str) -> dict[str, int]:
    counts = {}
    for word in text.split():
        word = word.strip(".,!?")
        counts[word] = counts.get(word, 0) + 1
    return counts
''',
        },
        "tests": {
            "test_words.py": '''from words import word_count


def test_counts_repeated_words():
    assert word_count("the cat the dog")["the"] == 2


def test_ignores_case():
    assert word_count("the cat The dog")["the"] == 2
''',
        },
        "hidden": {
            "test_words_hidden.py": '''from words import word_count


def test_all_caps_and_mixed_case():
    assert word_count("Apple apple APPLE") == {"apple": 3}


def test_punctuation_and_case():
    assert word_count("Hello, hello!") == {"hello": 2}
''',
        },
    },
    "09_cart_total": {
        "issue": "Cart.total ignores quantities. Two pens at 1.5 each should cost 3.0.",
        "files": {
            "prices.py": '''PRICES = {"pen": 1.5, "book": 12.0, "bag": 20.0}
''',
            "cart.py": '''from prices import PRICES


class Cart:
    def __init__(self):
        self.lines = {}

    def add(self, item: str, quantity: int = 1) -> None:
        self.lines[item] = self.lines.get(item, 0) + quantity

    def total(self) -> float:
        return sum(PRICES[item] for item in self.lines)
''',
        },
        "tests": {
            "test_cart.py": '''from cart import Cart


def test_quantity_counts():
    cart = Cart()
    cart.add("pen", 2)
    assert cart.total() == 3.0


def test_two_different_items():
    cart = Cart()
    cart.add("pen", 2)
    cart.add("book", 1)
    assert cart.total() == 15.0
''',
        },
        "hidden": {
            "test_cart_hidden.py": '''from cart import Cart


def test_adding_the_same_item_twice():
    cart = Cart()
    cart.add("bag")
    cart.add("bag", 2)
    assert cart.total() == 60.0


def test_empty_cart():
    assert Cart().total() == 0
''',
        },
    },
    "10_temperature": {
        "issue": "f_to_c gives the wrong result. 212 degrees Fahrenheit should be 100 degrees Celsius.",
        "files": {
            "convert.py": '''def c_to_f(celsius: float) -> float:
    return round(celsius * 9 / 5 + 32, 2)


def f_to_c(fahrenheit: float) -> float:
    return round((fahrenheit - 32) * 9 / 5, 2)
''',
        },
        "tests": {
            "test_convert.py": '''from convert import c_to_f, f_to_c


def test_boiling_point():
    assert f_to_c(212) == 100.0


def test_celsius_to_fahrenheit():
    assert c_to_f(100) == 212.0
''',
        },
        "hidden": {
            "test_convert_hidden.py": '''from convert import f_to_c


def test_freezing_point():
    assert f_to_c(32) == 0.0


def test_same_value_at_minus_forty():
    assert f_to_c(-40) == -40.0


def test_body_temperature():
    assert f_to_c(98.6) == 37.0
''',
        },
    },
    "11_email_check": {
        "issue": "is_valid_email accepts 'asha@' and other broken addresses.",
        "files": {
            "validate.py": '''def is_valid_email(value: str) -> bool:
    return "@" in value
''',
        },
        "tests": {
            "test_validate.py": '''from validate import is_valid_email


def test_normal_address():
    assert is_valid_email("asha@example.com")


def test_missing_domain():
    assert not is_valid_email("asha@")
''',
        },
        "hidden": {
            "test_validate_hidden.py": '''from validate import is_valid_email


def test_missing_name():
    assert not is_valid_email("@example.com")


def test_domain_without_dot():
    assert not is_valid_email("a@b")


def test_two_at_signs():
    assert not is_valid_email("a@@b.com")


def test_short_valid_address():
    assert is_valid_email("x@y.org")
''',
        },
    },
    "12_merge_intervals": {
        "issue": "merge gives wrong results when the intervals are not given in order.",
        "files": {
            "intervals.py": '''def merge(intervals: list[list[int]]) -> list[list[int]]:
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
''',
        },
        "tests": {
            "test_intervals.py": '''from intervals import merge


def test_sorted_input():
    assert merge([[1, 3], [2, 6], [8, 10]]) == [[1, 6], [8, 10]]


def test_unsorted_input():
    assert merge([[8, 10], [1, 3], [2, 6]]) == [[1, 6], [8, 10]]
''',
        },
        "hidden": {
            "test_intervals_hidden.py": '''from intervals import merge


def test_touching_intervals():
    assert merge([[5, 6], [1, 2], [2, 5]]) == [[1, 6]]


def test_empty_list():
    assert merge([]) == []


def test_contained_interval():
    assert merge([[4, 5], [1, 10]]) == [[1, 10]]
''',
        },
    },
    "13_moving_average": {
        "issue": "moving_average leaves out the last window. [1, 2, 3, 4] with window 2 should give three values.",
        "files": {
            "series.py": '''def moving_average(values: list[float], window: int) -> list[float]:
    result = []
    for start in range(len(values) - window):
        chunk = values[start:start + window]
        result.append(sum(chunk) / window)
    return result
''',
        },
        "tests": {
            "test_series.py": '''from series import moving_average


def test_window_of_two():
    assert moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]


def test_window_of_three():
    assert moving_average([2, 4, 6, 8, 10], 3) == [4.0, 6.0, 8.0]
''',
        },
        "hidden": {
            "test_series_hidden.py": '''from series import moving_average


def test_window_equal_to_length():
    assert moving_average([1, 2, 3], 3) == [2.0]


def test_window_bigger_than_list():
    assert moving_average([1, 2], 5) == []


def test_window_of_one():
    assert moving_average([5, 6], 1) == [5.0, 6.0]
''',
        },
    },
    "14_settings": {
        "issue": "retry_count returns 3 when the config says retries is 0. A value of 0 should be kept.",
        "files": {
            "config.py": '''def get_setting(config: dict, key: str, default):
    return config.get(key) or default
''',
            "app.py": '''from config import get_setting


def retry_count(config: dict) -> int:
    return get_setting(config, "retries", 3)


def is_debug(config: dict) -> bool:
    return get_setting(config, "debug", True)
''',
        },
        "tests": {
            "test_app.py": '''from app import retry_count


def test_default_when_missing():
    assert retry_count({}) == 3


def test_zero_is_kept():
    assert retry_count({"retries": 0}) == 0
''',
        },
        "hidden": {
            "test_app_hidden.py": '''from app import is_debug, retry_count


def test_false_is_kept():
    assert is_debug({"debug": False}) is False


def test_default_debug_when_missing():
    assert is_debug({}) is True


def test_normal_value():
    assert retry_count({"retries": 5}) == 5
''',
        },
    },
    "15_roman": {
        "issue": "to_roman gives the wrong answer for 1994. It should be MCMXCIV.",
        "files": {
            "roman.py": '''NUMERALS = [
    (1000, "M"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
    (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(number: int) -> str:
    result = ""
    for value, symbol in NUMERALS:
        while number >= value:
            result += symbol
            number -= value
    return result
''',
        },
        "tests": {
            "test_roman.py": '''from roman import to_roman


def test_small_number():
    assert to_roman(4) == "IV"


def test_year_1994():
    assert to_roman(1994) == "MCMXCIV"
''',
        },
        "hidden": {
            "test_roman_hidden.py": '''from roman import to_roman


def test_nine_hundred():
    assert to_roman(900) == "CM"


def test_year_1900():
    assert to_roman(1900) == "MCM"


def test_year_944():
    assert to_roman(944) == "CMXLIV"
''',
        },
    },
    "16_lru_cache": {
        "issue": "LRUCache removes the wrong item. An item that was just read should be kept.",
        "files": {
            "cache.py": '''from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        return self.data[key]

    def put(self, key, value) -> None:
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)
''',
        },
        "tests": {
            "test_cache.py": '''from cache import LRUCache


def test_reading_keeps_an_item():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    assert cache.get("a") == 1
    assert cache.get("b") is None


def test_missing_key():
    assert LRUCache(1).get("x") is None
''',
        },
        "hidden": {
            "test_cache_hidden.py": '''from cache import LRUCache


def test_repeated_reads_keep_the_item():
    cache = LRUCache(2)
    cache.put(1, "one")
    cache.put(2, "two")
    cache.get(1)
    cache.put(3, "three")
    cache.get(1)
    cache.put(4, "four")
    assert cache.get(1) == "one"
    assert cache.get(3) is None


def test_capacity_one():
    cache = LRUCache(1)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") is None
    assert cache.get("b") == 2
''',
        },
    },
    "17_title_case": {
        "issue": "title_case turns \"don't\" into \"Don'T\".",
        "files": {
            "text.py": '''def title_case(sentence: str) -> str:
    return sentence.title()
''',
        },
        "tests": {
            "test_text.py": '''from text import title_case


def test_plain_words():
    assert title_case("hello world") == "Hello World"


def test_apostrophe():
    assert title_case("don't stop") == "Don't Stop"
''',
        },
        "hidden": {
            "test_text_hidden.py": '''from text import title_case


def test_contraction_in_the_middle():
    assert title_case("it's a trap") == "It's A Trap"


def test_name_with_apostrophe():
    assert title_case("o'neil") == "O'neil"


def test_already_capital_letters():
    assert title_case("hELLO wORLD") == "Hello World"
''',
        },
    },
    "18_csv_line": {
        "issue": "parse_line splits a quoted value that contains a comma. 'a,\"b,c\",d' should give three fields.",
        "files": {
            "parse.py": '''def parse_line(line: str) -> list[str]:
    return [part.strip() for part in line.split(",")]
''',
        },
        "tests": {
            "test_parse.py": '''from parse import parse_line


def test_plain_line():
    assert parse_line("a,b,c") == ["a", "b", "c"]


def test_quoted_comma():
    assert parse_line('a,"b,c",d') == ["a", "b,c", "d"]
''',
        },
        "hidden": {
            "test_parse_hidden.py": '''from parse import parse_line


def test_quoted_first_field():
    assert parse_line('"x,y",z') == ["x,y", "z"]


def test_empty_field():
    assert parse_line("a,,b") == ["a", "", "b"]


def test_spaces_are_removed():
    assert parse_line("a , b ,c") == ["a", "b", "c"]
''',
        },
    },
    "19_transfer": {
        "issue": "bank.transfer takes money from the first account but the second account does not receive it.",
        "files": {
            "account.py": '''class Account:
    def __init__(self, balance: float = 0.0):
        self.balance = balance

    def deposit(self, amount: float) -> None:
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("not enough money")
        self.balance -= amount
''',
            "bank.py": '''from account import Account


def transfer(source: Account, target: Account, amount: float) -> None:
    source.withdraw(amount)
    source.deposit(amount)
''',
        },
        "tests": {
            "test_bank.py": '''from account import Account
from bank import transfer


def test_money_moves():
    source, target = Account(100), Account(50)
    transfer(source, target, 30)
    assert source.balance == 70
    assert target.balance == 80


def test_deposit_and_withdraw():
    account = Account(10)
    account.deposit(5)
    account.withdraw(3)
    assert account.balance == 12
''',
        },
        "hidden": {
            "test_bank_hidden.py": '''import pytest

from account import Account
from bank import transfer


def test_whole_balance_can_move():
    source, target = Account(40), Account(0)
    transfer(source, target, 40)
    assert (source.balance, target.balance) == (0, 40)


def test_not_enough_money_changes_nothing():
    source, target = Account(10), Account(10)
    with pytest.raises(ValueError):
        transfer(source, target, 25)
    assert (source.balance, target.balance) == (10, 10)
''',
        },
    },
    "20_grid_neighbors": {
        "issue": "neighbors returns cells outside the grid for cells on the bottom or right edge.",
        "files": {
            "grid.py": '''def neighbors(row: int, col: int, rows: int, cols: int) -> list[tuple[int, int]]:
    found = []
    for step_row, step_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        new_row, new_col = row + step_row, col + step_col
        if 0 <= new_row <= rows and 0 <= new_col <= cols:
            found.append((new_row, new_col))
    return sorted(found)
''',
        },
        "tests": {
            "test_grid.py": '''from grid import neighbors


def test_top_left_corner():
    assert neighbors(0, 0, 3, 3) == [(0, 1), (1, 0)]


def test_bottom_right_corner():
    assert neighbors(2, 2, 3, 3) == [(1, 2), (2, 1)]
''',
        },
        "hidden": {
            "test_grid_hidden.py": '''from grid import neighbors


def test_middle_cell():
    assert neighbors(1, 1, 3, 3) == [(0, 1), (1, 0), (1, 2), (2, 1)]


def test_single_cell_grid():
    assert neighbors(0, 0, 1, 1) == []


def test_right_edge_of_wide_grid():
    assert neighbors(0, 3, 2, 4) == [(0, 2), (1, 3)]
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
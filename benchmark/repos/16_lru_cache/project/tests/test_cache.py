from cache import LRUCache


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

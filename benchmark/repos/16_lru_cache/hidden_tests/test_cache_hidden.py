from cache import LRUCache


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

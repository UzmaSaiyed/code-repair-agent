from task_queue import Queue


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

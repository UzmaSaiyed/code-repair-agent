from task_queue import Queue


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

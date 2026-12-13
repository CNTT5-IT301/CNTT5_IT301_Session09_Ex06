"""4 bộ kiểm thử cho PackingQueue."""

import pytest

from hang_dong_goi import PackingQueue


def test_single_order():
    q = PackingQueue()
    q.enqueue("TK201")
    assert q.size() == 1
    assert q.peek() == "TK201"
    assert q.dequeue() == "TK201"
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None


def test_empty_then_reuse():
    q = PackingQueue()
    for code in ("TK101", "TK102", "TK103"):
        q.enqueue(code)
    assert q.peek() == "TK101"
    assert [q.dequeue(), q.dequeue(), q.dequeue()] == ["TK101", "TK102", "TK103"]
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None

    q.enqueue("TK104")
    q.enqueue("TK105")
    assert q.peek() == "TK104"
    assert [q.dequeue(), q.dequeue()] == ["TK104", "TK105"]
    assert q.size() == 0
    assert q.tail is None


def test_peek_and_dequeue_empty():
    q = PackingQueue()
    with pytest.raises(IndexError, match="hàng đợi rỗng"):
        q.peek()
    with pytest.raises(IndexError, match="hàng đợi rỗng"):
        q.dequeue()


def test_interleaved_enqueue_dequeue():
    q = PackingQueue()
    q.enqueue("TK301")
    q.enqueue("TK302")
    assert q.dequeue() == "TK301"
    q.enqueue("TK303")
    assert q.peek() == "TK302"
    assert q.dequeue() == "TK302"
    q.enqueue("TK304")
    assert q.dequeue() == "TK303"
    assert q.dequeue() == "TK304"
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None

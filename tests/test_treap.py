import math
import random

from treap_impl import Treap
from treap_impl.treap import _Node


def _check_heap_property(node: "_Node | None") -> bool:
    if node is None:
        return True
    if node.left is not None and node.left.priority > node.priority:
        return False
    if node.right is not None and node.right.priority > node.priority:
        return False
    return _check_heap_property(node.left) and _check_heap_property(node.right)


def _height(node: "_Node | None") -> int:
    if node is None:
        return 0
    return 1 + max(_height(node.left), _height(node.right))


class TestBasicOperations:
    def test_inorder_returns_keys_in_sorted_order(self):
        treap = Treap(rng=random.Random(1))
        for key in [5, 3, 8, 1, 4, 7, 9]:
            treap.insert(key)
        assert treap.inorder() == [1, 3, 4, 5, 7, 8, 9]

    def test_contains_reflects_inserted_and_deleted_keys(self):
        treap = Treap(rng=random.Random(1))
        treap.insert(5)
        assert treap.contains(5)
        assert not treap.contains(6)
        treap.delete(5)
        assert not treap.contains(5)

    def test_len_tracks_distinct_keys(self):
        treap = Treap(rng=random.Random(1))
        treap.insert(1)
        treap.insert(2)
        treap.insert(1)  # duplicate, ignored
        assert len(treap) == 2
        treap.delete(1)
        assert len(treap) == 1

    def test_deleting_a_key_not_present_is_a_no_op(self):
        treap = Treap(rng=random.Random(1))
        treap.insert(1)
        treap.delete(99)
        assert treap.inorder() == [1]


class TestHeapPropertyIsMaintained:
    def test_the_heap_property_holds_after_many_insertions(self):
        treap = Treap(rng=random.Random(2))
        for key in range(100):
            treap.insert(key)
        assert _check_heap_property(treap._root)

    def test_the_heap_property_holds_after_insertions_and_deletions(self):
        rng = random.Random(3)
        treap = Treap(rng=random.Random(4))
        present = set()
        for _ in range(500):
            key = rng.randint(0, 50)
            if rng.random() < 0.5:
                treap.insert(key)
                present.add(key)
            else:
                treap.delete(key)
                present.discard(key)
        assert _check_heap_property(treap._root)


class TestBalanceUnderSortedInsertion:
    def test_inserting_keys_in_sorted_order_still_produces_a_balanced_tree(self):
        """The core property that makes a treap useful at all: a
        plain unbalanced BST degrades to a linked list (height n)
        when keys arrive in sorted order, but a treap's randomized
        priorities make this balanced with high probability instead
        - checked here by inserting 2000 already-sorted keys and
        confirming the resulting height stays close to O(log n)
        rather than anywhere near O(n)."""
        treap = Treap(rng=random.Random(5))
        for key in range(2000):
            treap.insert(key)
        height = _height(treap._root)
        assert height < 10 * math.log2(2000)


class TestRandomStressAgainstASetReference:
    def test_many_random_operations_match_a_plain_set(self):
        """The core correctness property: a long sequence of random
        insert/delete/contains operations must leave the treap in
        exactly the state a plain Python set would be in -
        confirming the rotation-based insertion and the rotate-
        down-then-detach deletion never lose or duplicate a key."""
        rng = random.Random(6)
        treap = Treap(rng=random.Random(99))
        reference: set = set()

        for _ in range(3000):
            operation = rng.choice(["insert", "delete", "contains"])
            key = rng.randint(0, 200)
            if operation == "insert":
                treap.insert(key)
                reference.add(key)
            elif operation == "delete":
                treap.delete(key)
                reference.discard(key)
            else:
                assert treap.contains(key) == (key in reference)

        assert treap.inorder() == sorted(reference)
        assert len(treap) == len(reference)
        assert _check_heap_property(treap._root)

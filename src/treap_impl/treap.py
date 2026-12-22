"""A treap, built from scratch: a binary search tree ordered by key
(like any BST) that is simultaneously kept as a max-heap ordered by
a randomly assigned priority - the combination of a random
priority and heap-ordering rotations is what keeps the tree
balanced with high probability, in expectation O(log n) for every
operation, without any explicit balance bookkeeping (no colors, no
heights) the way AVL or red-black trees need."""

from __future__ import annotations

import random

__all__ = ["Treap"]


class _Node:
    __slots__ = ("key", "priority", "left", "right")

    def __init__(self, key, priority: float) -> None:
        self.key = key
        self.priority = priority
        self.left: "_Node | None" = None
        self.right: "_Node | None" = None


def _rotate_right(node: _Node) -> _Node:
    """Promotes `node.left` to take `node`'s place, pushing `node`
    down to become its own former left child's right subtree - used
    when a left child's priority exceeds its parent's, to restore
    the max-heap property while preserving in-order (BST) structure."""
    new_root = node.left
    node.left = new_root.right
    new_root.right = node
    return new_root


def _rotate_left(node: _Node) -> _Node:
    """The mirror image of `_rotate_right`: promotes `node.right`."""
    new_root = node.right
    node.right = new_root.left
    new_root.left = node
    return new_root


class Treap:
    """A BST ordered by key, balanced via randomly assigned
    priorities kept in max-heap order: any node's priority is
    always at least as large as either of its children's. Because
    priorities are assigned independently at random on insertion,
    the tree's shape is equivalent (in distribution) to what you'd
    get from inserting the same keys in a uniformly random order
    into a plain BST - which is balanced with high probability,
    even though the keys themselves might arrive in sorted (worst-
    case-for-a-plain-BST) order.
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        self._root: _Node | None = None
        self._size = 0
        self._rng = rng if rng is not None else random.Random()

    def __len__(self) -> int:
        return self._size

    def insert(self, key) -> None:
        if self.contains(key):
            return
        priority = self._rng.random()
        self._root = self._insert(self._root, key, priority)
        self._size += 1

    def _insert(self, node: _Node | None, key, priority: float) -> _Node:
        if node is None:
            return _Node(key, priority)

        if key < node.key:
            node.left = self._insert(node.left, key, priority)
            if node.left.priority > node.priority:
                node = _rotate_right(node)
        elif key > node.key:
            node.right = self._insert(node.right, key, priority)
            if node.right.priority > node.priority:
                node = _rotate_left(node)

        return node

    def contains(self, key) -> bool:
        node = self._root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def delete(self, key) -> None:
        if not self.contains(key):
            return
        self._root = self._delete(self._root, key)
        self._size -= 1

    def _delete(self, node: _Node | None, key) -> _Node | None:
        if node is None:
            return None

        if key < node.key:
            node.left = self._delete(node.left, key)
        elif key > node.key:
            node.right = self._delete(node.right, key)
        else:
            # Rotate the lower-priority child up, repeatedly, until
            # this node becomes a leaf (or has only one child left),
            # then simply detach it - this keeps the heap property
            # intact throughout, rather than needing a separate
            # "find the successor" step the way plain BST deletion
            # does.
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            if node.left.priority > node.right.priority:
                node = _rotate_right(node)
                node.right = self._delete(node.right, key)
            else:
                node = _rotate_left(node)
                node.left = self._delete(node.left, key)

        return node

    def inorder(self) -> list:
        """Every key in sorted order - a plain consequence of the
        BST structure, unaffected by whatever the priorities
        happen to be."""
        result: list = []
        self._inorder(self._root, result)
        return result

    def _inorder(self, node: _Node | None, result: list) -> None:
        if node is None:
            return
        self._inorder(node.left, result)
        result.append(node.key)
        self._inorder(node.right, result)

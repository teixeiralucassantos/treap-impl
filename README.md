# treap-impl

A treap, built entirely from scratch: a binary search tree ordered
by key that is simultaneously kept as a max-heap ordered by a
randomly assigned priority - the combination is what keeps the
tree balanced with high probability, without any explicit balance
bookkeeping the way AVL or red-black trees need.

## Decisions worth knowing

- **Every key gets an independently random priority on insertion**,
  and rotations restore heap order (a child's priority must never
  exceed its parent's) whenever an insertion or deletion would
  otherwise violate it. Because priorities are random, the tree's
  resulting shape is equivalent in distribution to inserting the
  same keys in a uniformly random order into a plain, unbalanced
  BST - which is balanced with high probability, even when the
  actual keys arrive in sorted order (the worst case for a plain
  BST, which would degrade to a linked list).
- **Deletion rotates the lower-priority child upward repeatedly
  until the node being removed becomes a leaf**, then simply
  detaches it - rather than the "find the in-order successor and
  swap values" approach plain BST deletion typically uses. This
  keeps the heap property intact throughout the whole operation,
  since every rotation performed is already a normal heap-fixing
  rotation.
- **Balance is verified empirically, not just asserted.** Inserting
  5000 already-sorted keys (step-by-step, the worst case for an
  unbalanced BST) produces a tree whose height stays close to
  log₂(n) rather than anywhere near n - checked directly in both
  the tests and the demo, confirming the probabilistic balance
  argument actually holds in practice, not just in theory.

## Usage

```python
from treap_impl import Treap

treap = Treap()
treap.insert(5)
treap.insert(3)
treap.insert(8)
treap.contains(3)   # True
treap.inorder()     # [3, 5, 8]
treap.delete(5)
```

## Tests

`pytest` (8 tests) plus an end-to-end demo: inserting 5000 already-
sorted timestamps and confirming the resulting tree stays balanced,
batch deletion with both the BST and heap properties re-verified
afterward, and a 5000-operation random stress test (insert/delete/
contains) matched against a plain Python set.

- `test_inserting_keys_in_sorted_order_still_produces_a_balanced_tree`
  is the most distinctive check here - it's specifically testing
  the property that makes a treap worth using at all (balance
  despite adversarial insertion order), not just that operations
  behave correctly in isolation.
- `test_many_random_operations_match_a_plain_set` is the strongest
  general correctness check - confirming the rotation-based
  insertion and rotate-down-then-detach deletion never lose,
  duplicate, or misplace a key across thousands of mixed operations.

## Known limitations

- Balance is probabilistic, not guaranteed - an extraordinarily
  unlucky sequence of random priorities could in principle produce
  an unbalanced tree, though this becomes vanishingly unlikely as
  the tree grows (and is not something this test suite, which uses
  fixed random seeds, can rule out in general).
- There is no rebalancing based on access frequency or any other
  adaptive strategy; priorities are assigned once at insertion and
  never changed afterward.

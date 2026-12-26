# Doubly linked route

A route can visit the same station twice. Each visit is a distinct node with links in both directions. Edits use a node as an anchor, so changing the first visit leaves the later one in place.

Run `python route.py` with Python 3.11 or later. The example inserts Hill after the first Park visit, prints the route in both directions and undoes the change. Assertions check the length and endpoint identities.

```text
[A: Park] <-> [B: Quay] <-> [A: Park]
[A: Park] <-> [C: Hill] <-> [B: Quay] <-> [A: Park]
```

The core classes come from my route editor. The example uses fictional stops in place of course data. See ServiceRoute for deletion, replacement, block moves and undo.

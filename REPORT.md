# Report - graph-algorithms-toolkit

Date: 2026-12-30
Track: software / CS engineering

## Objective

Implement the standard graph algorithms (traversal, shortest path,
MST, topological sort) from scratch, readable enough to revise from,
and verify them properly - especially against brute force on random
inputs, not just one hand-worked example.

## How it works

- `Graph`: adjacency dict of dicts; parallel edges keep the cheaper
  weight; edge-list file parsing with comments and line-numbered
  errors.
- BFS/DFS return visit order + parent map (so paths reconstruct).
- Dijkstra: binary heap, early exit when the goal settles, negative
  edges rejected up front. A*: same core idea with a heuristic
  callable; heuristic 0 degrades to Dijkstra.
- Kruskal sorts edges and uses union-find (path compression + union
  by rank); Prim grows one tree with a heap. Both reject directed
  graphs. Kruskal returns a spanning forest if disconnected.
- Topological sort: Kahn's algorithm; leftover nodes mean a cycle,
  which raises instead of returning a partial order.
- ASCII visualisation: nodes placed on a grid, path nodes bracketed.

## Tests actually run

`python3 -m unittest discover -s tests` on 2026-12-30:

```
Ran 18 tests in 0.165s
OK
```

Randomised checks (fixed seeds, so reproducible): Dijkstra vs
Bellman-Ford on 60 random graphs; A* vs Dijkstra cost on 40;
Kruskal vs brute-force spanning-tree enumeration on 30 small graphs;
Prim/Kruskal agreement on 30; topological validity on 30 random
DAGs. Plus known-answer tests (shortest path A->F = 7, MST total
= 12 on the demo graph), unreachable nodes, negative-edge and cycle
rejection, union-find, file parsing, visualisation.

Demo (`python3 main.py`) output in the README is from a real run.

## Limitations (honest)

- Pure Python, no performance work; fine for learning-scale graphs.
- A* heuristic correctness (admissibility) is the caller's problem;
  the demo's Euclidean heuristic is admissible only because the
  minimum edge weight there is 1.
- ASCII map needs hand-supplied node positions; no auto-layout.
- No Bellman-Ford/Floyd-Warshall in the library itself (Bellman-Ford
  exists only as a test reference).

## Next steps

1. Add Bellman-Ford + negative-cycle detection as a real feature.
2. Grid-world A* demo (robot path planning ties into my arm project).
3. Strongly connected components (Kosaraju/Tarjan).
4. Simple force-directed layout so the ASCII map works without
   hand-placed coordinates.

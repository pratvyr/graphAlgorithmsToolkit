# graph-algorithms-toolkit

The classic graph algorithms from my DSA course, implemented cleanly
in Python with tests that actually check them - including randomised
tests against brute-force references, because "looks right on the
example" is how bugs survive.

I'm a 2nd-year ECE student at DTU; this is my software/CS practice
repo for the algorithms that keep showing up in interviews and in
embedded path-planning problems.

## What's inside

- `graph_toolkit/graph.py` - adjacency-list graph, directed or
  undirected, weighted, parses `A B weight` edge-list files.
- `graph_toolkit/algorithms.py` - BFS, DFS, Dijkstra, A* (pluggable
  heuristic), Prim, Kruskal, topological sort (Kahn's algorithm,
  cycle detection included).
- `graph_toolkit/union_find.py` - disjoint set with path compression
  and union by rank (Kruskal uses it).
- `graph_toolkit/visualise.py` - ASCII grid map with the path marked,
  plus `A -4-> B -1-> E` style path formatting.

Error handling: negative edges are rejected for Dijkstra/A*, MST on
a directed graph raises, topological sort on a cyclic graph raises,
unknown nodes raise `KeyError` instead of silently doing nothing.

## Run it

```bash
python3 main.py                          # built-in demo graph
python3 main.py examples/campus.txt A F  # your own edge list
python3 -m unittest discover -s tests -v
```

Sample output (real run, 2026-12-30):

```
$ python3 main.py
graph: 6 nodes, 8 edges
BFS order: A B D C E F
DFS order: A D F C B E
Dijkstra A -> F: A -4-> B -1-> E -2-> F  (total 7)
A*       A -> F: A -4-> B -1-> E -2-> F  (total 7)
Kruskal MST total=12: B-E(1), A-D(2), E-F(2), B-C(3), A-B(4)
Prim MST total=12: A-D(2), A-B(4), B-E(1), E-F(2), B-C(3)

map ([x] = shortest path):
 [A]   [B]   (C)
 (D)   [E]   [F]
```

## Tests

18 tests, including:

- Dijkstra vs a Bellman-Ford reference on 60 random graphs
  (directed and undirected, fixed seed).
- A* cost vs Dijkstra cost on 40 random graphs.
- Kruskal vs brute-force enumeration of all spanning trees on
  30 small random graphs; Prim vs Kruskal agreement on 30 more.
- Topological order validity on 30 random DAGs.
- Known-answer, unreachable-node, cycle and bad-input cases.

MIT licensed.

"""CLI demo: a small campus-map-like graph, every algorithm on it.

    python3 main.py                 # built-in demo graph
    python3 main.py examples/campus.txt A F
"""
import argparse
import math
import sys

from graph_toolkit import (
    Graph, astar, bfs, dfs, dijkstra, format_path, kruskal, prim, render_grid,
)
from graph_toolkit.algorithms import _reconstruct

# Rough grid positions so the ASCII map looks like the layout.
POSITIONS = {
    "A": (0, 0), "B": (1, 0), "C": (2, 0),
    "D": (0, 1), "E": (1, 1), "F": (2, 1),
}
EDGES = [
    ("A", "B", 4), ("A", "D", 2), ("B", "C", 3), ("B", "E", 1),
    ("D", "E", 5), ("E", "F", 2), ("C", "F", 6), ("D", "F", 9),
]


def demo_graph():
    graph = Graph()
    for u, v, w in EDGES:
        graph.add_edge(u, v, w)
    return graph


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="edge list file: 'A B weight' per line")
    parser.add_argument("start", nargs="?", default="A")
    parser.add_argument("goal", nargs="?", default="F")
    args = parser.parse_args(argv)

    try:
        if args.file:
            with open(args.file, encoding="utf-8") as fh:
                graph = Graph.from_edge_lines(fh)
            positions = None
        else:
            graph, positions = demo_graph(), POSITIONS

        print(f"graph: {len(graph)} nodes, {len(graph.edges())} edges")
        print("BFS order:", " ".join(map(str, bfs(graph, args.start)[0])))
        print("DFS order:", " ".join(map(str, dfs(graph, args.start)[0])))

        dist, parent = dijkstra(graph, args.start)
        path = _reconstruct(parent, args.start, args.goal)
        print(f"Dijkstra {args.start} -> {args.goal}:", format_path(graph, path))

        def heuristic(node):
            if not positions or node not in positions or args.goal not in positions:
                return 0
            (x1, y1), (x2, y2) = positions[node], positions[args.goal]
            return math.hypot(x1 - x2, y1 - y2)  # admissible: min edge weight is 1

        apath, acost = astar(graph, args.start, args.goal, heuristic)
        print(f"A*       {args.start} -> {args.goal}:", format_path(graph, apath))

        for name, (edges, total) in [("Kruskal", kruskal(graph)), ("Prim", prim(graph))]:
            pretty = ", ".join(f"{u}-{v}({w})" for u, v, w in edges)
            print(f"{name} MST total={total}: {pretty}")

        if positions:
            print("\nmap ([x] = shortest path):")
            print(render_grid(positions, path))
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

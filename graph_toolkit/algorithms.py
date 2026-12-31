"""The classic graph algorithms, written to be read.

Shortest paths: Dijkstra, A*. Traversals: BFS, DFS.
Spanning trees: Prim, Kruskal. Ordering: topological sort (Kahn).
"""
import heapq
import math
from collections import deque

from .union_find import UnionFind


def _require(graph, node):
    if node not in graph:
        raise KeyError(f"node {node!r} not in graph")


def _reconstruct(parent, start, goal):
    if goal not in parent:
        return None
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    return path[::-1]


def bfs(graph, start):
    """Return (visit_order, parent) for breadth-first search."""
    _require(graph, start)
    order, parent, seen = [], {start: None}, {start}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for nbr in graph.neighbours(node):
            if nbr not in seen:
                seen.add(nbr)
                parent[nbr] = node
                queue.append(nbr)
    return order, parent


def dfs(graph, start):
    """Return (visit_order, parent) for depth-first search (iterative)."""
    _require(graph, start)
    order, parent, seen = [], {start: None}, set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        order.append(node)
        for nbr in graph.neighbours(node):
            if nbr not in seen:
                if nbr not in parent:
                    parent[nbr] = node
                stack.append(nbr)
    return order, parent


def shortest_path_bfs(graph, start, goal):
    """Fewest-edges path (weights ignored), or None if unreachable."""
    _, parent = bfs(graph, start)
    _require(graph, goal)
    if goal == start:
        return [start]
    return _reconstruct(parent, start, goal)


def _check_non_negative(graph):
    for u, v, w in graph.edges():
        if w < 0:
            raise ValueError(f"negative edge {u!r}->{v!r} ({w}); Dijkstra/A* need w >= 0")


def dijkstra(graph, start, goal=None):
    """Return (distances, parent). Unreachable nodes get math.inf.
    Stops early once ``goal`` is settled, if given."""
    _require(graph, start)
    _check_non_negative(graph)
    dist = {node: math.inf for node in graph.nodes}
    dist[start] = 0
    parent = {start: None}
    heap = [(0, start)]
    settled = set()
    while heap:
        d, node = heapq.heappop(heap)
        if node in settled:
            continue
        settled.add(node)
        if node == goal:
            break
        for nbr, w in graph.neighbours(node).items():
            nd = d + w
            if nd < dist[nbr]:
                dist[nbr] = nd
                parent[nbr] = node
                heapq.heappush(heap, (nd, nbr))
    return dist, parent


def astar(graph, start, goal, heuristic=None):
    """A* search. heuristic(node) estimates the remaining cost
    (default 0, which makes it Dijkstra). Returns (path, cost) or
    (None, inf) if the goal is unreachable."""
    _require(graph, start)
    _require(graph, goal)
    _check_non_negative(graph)
    h = heuristic or (lambda node: 0)
    g_score = {start: 0}
    parent = {start: None}
    heap = [(h(start), 0, start)]
    settled = set()
    while heap:
        _, g, node = heapq.heappop(heap)
        if node in settled:
            continue
        settled.add(node)
        if node == goal:
            return _reconstruct(parent, start, goal), g
        for nbr, w in graph.neighbours(node).items():
            ng = g + w
            if ng < g_score.get(nbr, math.inf):
                g_score[nbr] = ng
                parent[nbr] = node
                heapq.heappush(heap, (ng + h(nbr), ng, nbr))
    return None, math.inf


def kruskal(graph):
    """Minimum spanning forest. Returns (edges, total_weight)."""
    if graph.directed:
        raise ValueError("MST needs an undirected graph")
    uf = UnionFind(graph.nodes)
    chosen, total = [], 0
    for u, v, w in sorted(graph.edges(), key=lambda e: e[2]):
        if uf.union(u, v):
            chosen.append((u, v, w))
            total += w
    return chosen, total


def prim(graph, start=None):
    """Minimum spanning tree from ``start`` (its component only).
    Returns (edges, total_weight)."""
    if graph.directed:
        raise ValueError("MST needs an undirected graph")
    if len(graph) == 0:
        return [], 0
    start = graph.nodes[0] if start is None else start
    _require(graph, start)
    in_tree = {start}
    heap = [(w, start, v) for v, w in graph.neighbours(start).items()]
    heapq.heapify(heap)
    chosen, total = [], 0
    while heap:
        w, u, v = heapq.heappop(heap)
        if v in in_tree:
            continue
        in_tree.add(v)
        chosen.append((u, v, w))
        total += w
        for nbr, nw in graph.neighbours(v).items():
            if nbr not in in_tree:
                heapq.heappush(heap, (nw, v, nbr))
    return chosen, total


def topological_sort(graph):
    """Kahn's algorithm. Raises ValueError if the graph has a cycle."""
    if not graph.directed:
        raise ValueError("topological sort needs a directed graph")
    indegree = {node: 0 for node in graph.nodes}
    for _, v, _ in graph.edges():
        indegree[v] += 1
    queue = deque(sorted((n for n, d in indegree.items() if d == 0), key=str))
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nbr in graph.neighbours(node):
            indegree[nbr] -= 1
            if indegree[nbr] == 0:
                queue.append(nbr)
    if len(order) != len(graph):
        raise ValueError("graph has a cycle; no topological order exists")
    return order

import itertools
import math
import random
import unittest

from graph_toolkit import (
    Graph, UnionFind, astar, bfs, dfs, dijkstra, format_path,
    kruskal, prim, render_grid, shortest_path_bfs, topological_sort,
)


def sample_graph():
    g = Graph()
    for u, v, w in [("A", "B", 4), ("A", "D", 2), ("B", "C", 3), ("B", "E", 1),
                    ("D", "E", 5), ("E", "F", 2), ("C", "F", 6), ("D", "F", 9)]:
        g.add_edge(u, v, w)
    return g


def random_graph(rng, n, edge_prob=0.4, directed=False, max_weight=10):
    g = Graph(directed=directed)
    for i in range(n):
        g.add_node(i)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if not directed and j < i:
                continue
            if rng.random() < edge_prob:
                g.add_edge(i, j, rng.randint(1, max_weight))
    return g


def bellman_ford(graph, start):
    """Brute-force-ish reference to check Dijkstra against."""
    dist = {node: math.inf for node in graph.nodes}
    dist[start] = 0
    for _ in range(len(graph) - 1):
        changed = False
        for u, v, w in graph.edges():
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
            if not graph.directed and dist[v] + w < dist[u]:
                dist[u] = dist[v] + w
                changed = True
        if not changed:
            break
    return dist


class TraversalTest(unittest.TestCase):
    def test_bfs_visits_neighbours_first(self):
        order, _ = bfs(sample_graph(), "A")
        self.assertEqual(order[0], "A")
        self.assertEqual(set(order), set("ABCDEF"))
        self.assertLess(order.index("B"), order.index("F"))

    def test_dfs_visits_everything_reachable(self):
        order, _ = dfs(sample_graph(), "A")
        self.assertEqual(set(order), set("ABCDEF"))

    def test_bfs_shortest_path_fewest_edges(self):
        path = shortest_path_bfs(sample_graph(), "A", "F")
        self.assertEqual(len(path), 3)  # A-D-F, even though it is not cheapest

    def test_unreachable(self):
        g = sample_graph()
        g.add_node("Z")
        self.assertIsNone(shortest_path_bfs(g, "A", "Z"))
        dist, _ = dijkstra(g, "A")
        self.assertEqual(dist["Z"], math.inf)


class ShortestPathTest(unittest.TestCase):
    def test_dijkstra_known_answer(self):
        dist, _ = dijkstra(sample_graph(), "A")
        # A->B(4) B->E(1) E->F(2) = 7 beats A->D(2) D->E(5) E->F(2) = 9.
        self.assertEqual(dist["F"], 7)

    def test_astar_matches_dijkstra_cost(self):
        path, cost = astar(sample_graph(), "A", "F")
        self.assertEqual(cost, 7)
        self.assertEqual(path, ["A", "B", "E", "F"])

    def test_negative_edge_rejected(self):
        g = Graph()
        g.add_edge("A", "B", -1)
        with self.assertRaises(ValueError):
            dijkstra(g, "A")

    def test_dijkstra_vs_bellman_ford_random(self):
        rng = random.Random(42)
        for trial in range(60):
            g = random_graph(rng, n=8, directed=(trial % 2 == 0))
            got, _ = dijkstra(g, 0)
            want = bellman_ford(g, 0)
            self.assertEqual(got, want, f"trial {trial}")

    def test_astar_vs_dijkstra_random(self):
        rng = random.Random(7)
        for _ in range(40):
            g = random_graph(rng, n=9)
            dist, _ = dijkstra(g, 0)
            _, cost = astar(g, 0, 8)
            self.assertEqual(cost, dist[8])


class MstTest(unittest.TestCase):
    def test_known_mst(self):
        _, total_k = kruskal(sample_graph())
        _, total_p = prim(sample_graph())
        self.assertEqual(total_k, total_p)
        self.assertEqual(total_k, 2 + 1 + 2 + 3 + 4)  # AD, BE, EF, BC, AB

    def test_mst_vs_brute_force_random(self):
        rng = random.Random(123)
        for _ in range(30):
            g = random_graph(rng, n=6, edge_prob=0.7)
            edges, total = kruskal(g)
            # Brute force: cheapest subset of n-1 edges that connects all.
            best = math.inf
            for combo in itertools.combinations(g.edges(), len(g) - 1):
                uf = UnionFind(g.nodes)
                ok = all(uf.union(u, v) for u, v, _ in combo)
                if ok:
                    best = min(best, sum(w for _, _, w in combo))
            if best is math.inf:
                continue  # disconnected; Kruskal gives a forest
            self.assertEqual(total, best)
            self.assertEqual(len(edges), len(g) - 1)

    def test_prim_kruskal_agree_random(self):
        rng = random.Random(99)
        for _ in range(30):
            g = random_graph(rng, n=10, edge_prob=0.5)
            _, tk = kruskal(g)
            # Prim only spans start's component; compare on connected graphs.
            order, _ = bfs(g, g.nodes[0])
            if len(order) == len(g):
                _, tp = prim(g)
                self.assertEqual(tk, tp)


class TopoTest(unittest.TestCase):
    def test_course_order(self):
        g = Graph(directed=True)
        for u, v in [("maths", "dsa"), ("maths", "signals"),
                     ("dsa", "os"), ("signals", "embedded")]:
            g.add_edge(u, v)
        order = topological_sort(g)
        pos = {node: i for i, node in enumerate(order)}
        for u, v, _ in g.edges():
            self.assertLess(pos[u], pos[v])

    def test_cycle_rejected(self):
        g = Graph(directed=True)
        g.add_edge("A", "B")
        g.add_edge("B", "A")
        with self.assertRaises(ValueError):
            topological_sort(g)

    def test_random_dag_order_is_valid(self):
        rng = random.Random(5)
        for _ in range(30):
            g = Graph(directed=True)
            for i in range(10):
                g.add_node(i)
                for j in range(i + 1, 10):
                    if rng.random() < 0.3:
                        g.add_edge(i, j)
            order = topological_sort(g)
            pos = {node: i for i, node in enumerate(order)}
            for u, v, _ in g.edges():
                self.assertLess(pos[u], pos[v])


class MiscTest(unittest.TestCase):
    def test_union_find(self):
        uf = UnionFind([1, 2, 3])
        self.assertTrue(uf.union(1, 2))
        self.assertFalse(uf.union(1, 2))
        self.assertTrue(uf.connected(1, 2))
        self.assertFalse(uf.connected(1, 3))

    def test_edge_file_parsing(self):
        g = Graph.from_edge_lines(["# comment", "A B 4", "B C", ""])
        self.assertEqual(len(g), 3)
        with self.assertRaises(ValueError):
            Graph.from_edge_lines(["A B heavy"])

    def test_visualise(self):
        text = render_grid({"A": (0, 0), "B": (1, 0)}, path=["A"])
        self.assertIn("[A]", text)
        self.assertIn("(B)", text)
        self.assertIn("total 7", format_path(sample_graph(), ["A", "B", "E", "F"]))


if __name__ == "__main__":
    unittest.main()

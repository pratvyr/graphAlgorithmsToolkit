"""A small adjacency-list graph. Nodes can be any hashable (strings
in the examples); edge weights are numbers, default 1.
"""


class Graph:
    def __init__(self, directed=False):
        self.directed = directed
        self._adj = {}  # node -> {neighbour: weight}

    def add_node(self, node):
        self._adj.setdefault(node, {})

    def add_edge(self, u, v, weight=1):
        self.add_node(u)
        self.add_node(v)
        # Parallel edges: keep the cheaper one, it is never worse.
        if v not in self._adj[u] or weight < self._adj[u][v]:
            self._adj[u][v] = weight
        if not self.directed:
            if u not in self._adj[v] or weight < self._adj[v][u]:
                self._adj[v][u] = weight

    @property
    def nodes(self):
        return list(self._adj)

    def neighbours(self, node):
        if node not in self._adj:
            raise KeyError(f"node {node!r} not in graph")
        return dict(self._adj[node])

    def edges(self):
        """Each undirected edge once; directed edges as stored."""
        seen = []
        done = set()
        for u, nbrs in self._adj.items():
            for v, w in nbrs.items():
                if not self.directed and (v, u) in done:
                    continue
                done.add((u, v))
                seen.append((u, v, w))
        return seen

    def __contains__(self, node):
        return node in self._adj

    def __len__(self):
        return len(self._adj)

    @classmethod
    def from_edge_lines(cls, lines, directed=False):
        """Parse 'A B' or 'A B weight' lines; '#' starts a comment."""
        graph = cls(directed=directed)
        for lineno, line in enumerate(lines, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) == 2:
                u, v, w = parts[0], parts[1], 1
            elif len(parts) == 3:
                u, v = parts[0], parts[1]
                try:
                    w = float(parts[2])
                except ValueError:
                    raise ValueError(f"line {lineno}: bad weight {parts[2]!r}") from None
                if w == int(w):
                    w = int(w)
            else:
                raise ValueError(f"line {lineno}: expected 'A B [weight]', got {line!r}")
            graph.add_edge(u, v, w)
        return graph

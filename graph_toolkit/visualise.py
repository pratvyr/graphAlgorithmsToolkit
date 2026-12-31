"""Crude but honest ASCII visualisation.

Give each node an (x, y) grid position; nodes on the path are drawn
in [brackets], others in (parens). Good enough to eyeball whether a
path makes sense in a terminal.
"""


def format_path(graph, path):
    """'A -4-> B -2-> C  (total 6)'"""
    if not path:
        return "(no path)"
    parts, total = [str(path[0])], 0
    for u, v in zip(path, path[1:]):
        w = graph.neighbours(u)[v]
        total += w
        parts.append(f"-{w}-> {v}")
    return " ".join(parts) + f"  (total {total})"


def render_grid(positions, path=None):
    """positions: {node: (x, y)}. y grows downwards, like screen rows."""
    if not positions:
        return "(empty)"
    on_path = set(path or [])
    xs = [x for x, _ in positions.values()]
    ys = [y for _, y in positions.values()]
    cells = {(x, y): node for node, (x, y) in positions.items()}
    lines = []
    for y in range(min(ys), max(ys) + 1):
        row = []
        for x in range(min(xs), max(xs) + 1):
            node = cells.get((x, y))
            if node is None:
                row.append("   .  ")
            elif node in on_path:
                row.append(f" [{node}] ".center(6))
            else:
                row.append(f" ({node}) ".center(6))
        lines.append("".join(row).rstrip())
    return "\n".join(lines)

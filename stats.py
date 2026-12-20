import random
from graph import load_graph, reverse_graph
from dijkstra import dijkstra
from astar import astar
from bidirectional import bidirectional

coords, adj = load_graph()
radj = reverse_graph(adj)
nodes = list(coords)
random.seed(11)

# (label, min meters, max meters)
buckets = [
    ('0-1 km', 0, 1000),
    ('1-3 km', 1000, 3000),
    ('3-6 km', 3000, 6000),
    ('6-10 km', 6000, 10000),
    ('10+ km', 10000, float('inf')),
]
PER_BUCKET = 40
data = {label: [] for label, _, _ in buckets}

attempts = 0
while attempts < 6000 and any(len(v) < PER_BUCKET for v in data.values()):
    attempts += 1
    s, g = random.sample(nodes, 2)
    path, dist, ex_d = dijkstra(adj, s, g)
    if path is None:
        continue
    for label, lo, hi in buckets:
        if lo <= dist < hi and len(data[label]) < PER_BUCKET:
            _, _, ex_a = astar(adj, coords, s, g)
            _, _, ex_b = bidirectional(adj, radj, s, g)
            data[label].append((len(ex_d), len(ex_a), len(ex_b)))
            break

print(f'{"route length":<14}{"routes":>7}{"Dijkstra":>10}{"A*":>8}{"Bidir":>8}{"A* saves":>10}')
for label, _, _ in buckets:
    rows = data[label]
    if not rows:
        print(f'{label:<14}{0:>7}')
        continue
    n = len(rows)
    d = sum(r[0] for r in rows) / n
    a = sum(r[1] for r in rows) / n
    b = sum(r[2] for r in rows) / n
    print(f'{label:<14}{n:>7}{d:>10.0f}{a:>8.0f}{b:>8.0f}{(1 - a / d) * 100:>9.0f}%')
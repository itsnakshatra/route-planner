import random
import time
from graph import load_graph, reverse_graph
from dijkstra import dijkstra
from astar import astar
from bidirectional import bidirectional

coords, adj = load_graph()
radj = reverse_graph(adj)
nodes = list(coords)
random.seed(7)

N = 200   # number of random routes to test

algos = {
    'Dijkstra':      lambda s, g: dijkstra(adj, s, g),
    'A*':            lambda s, g: astar(adj, coords, s, g),
    'Bidirectional': lambda s, g: bidirectional(adj, radj, s, g),
}

total_explored = {name: 0 for name in algos}
total_ms = {name: 0.0 for name in algos}
mismatches = 0
used = 0

while used < N:
    s, g = random.sample(nodes, 2)
    results = {}
    for name, fn in algos.items():
        t = time.perf_counter()
        path, dist, explored = fn(s, g)
        ms = (time.perf_counter() - t) * 1000
        results[name] = (dist, len(explored), ms)

    if results['Dijkstra'][0] is None:
        continue                         # no route between these two, skip the pair

    used += 1
    base = results['Dijkstra'][0]
    for name in algos:
        dist, count, ms = results[name]
        total_explored[name] += count
        total_ms[name] += ms
        if dist is None or abs(dist - base) > 0.01:
            mismatches += 1

print(f'routes tested: {used}')
print(f'distance mismatches vs Dijkstra: {mismatches}  (must be 0)\n')
print(f'{"algorithm":<15}{"avg nodes explored":>20}{"avg time (ms)":>16}')
for name in algos:
    print(f'{name:<15}{total_explored[name] / used:>20.0f}{total_ms[name] / used:>16.1f}')
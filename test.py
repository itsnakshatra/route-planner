import random
import time
from graph import load_graph
from dijkstra import dijkstra

coords, adj = load_graph()
nodes = list(coords)

random.seed(1)    # same random pair every run, so results are comparable
start, goal = random.sample(nodes, 2)

t = time.perf_counter()
path, dist, explored = dijkstra(adj, start, goal)
ms = (time.perf_counter() - t) * 1000

print('start:', start, ' goal:', goal)
if path is None:
    print('no route found')
else:
    print(f'distance: {dist / 1000:.2f} km')
    print('intersections on route:', len(path))
    print('nodes explored:', len(explored))
    print(f'time: {ms:.1f} ms')
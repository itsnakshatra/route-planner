import json

def load_graph(path='graph.json'):
    with open(path) as f:
        data = json.load(f)

    # JSON turns integer keys into strings, so convert them back
    coords = {int(k): (v['lat'], v['lon']) for k, v in data['nodes'].items()}

    # adjacency list: node -> {neighbor: road length in meters}
    adj = {node: {} for node in coords}
    for e in data['edges']:
        u, v, w = e['from'], e['to'], e['length']
        # two roads can join the same pair of intersections, keep the shorter one
        if v not in adj[u] or w < adj[u][v]:
            adj[u][v] = w

    return coords, adj

def reverse_graph(adj):
    # same roads, but every direction flipped: used to search backwards from the goal
    radj = {node: {} for node in adj}
    for u, neighbors in adj.items():
        for v, w in neighbors.items():
            radj[v][u] = w
    return radj
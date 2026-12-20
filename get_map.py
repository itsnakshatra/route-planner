import osmnx as ox
import json

ox.settings.log_console = True
ox.settings.requests_timeout = 300

PLACE = 'Bhubaneswar, Odisha, India'

G = ox.graph_from_place(PLACE, network_type='drive')
print('intersections:', len(G.nodes))
print('road segments:', len(G.edges))

nodes = {}
for node_id, data in G.nodes(data=True):
    nodes[node_id] = {'lat': round(data['y'], 6), 'lon': round(data['x'], 6)}

edges = []
for u, v, data in G.edges(data=True):
    kind = data.get('highway', 'road')
    if isinstance(kind, list):
        kind = kind[0]
    edges.append({'from': u, 'to': v, 'length': round(data['length'], 1), 'type': kind})

with open('graph.json', 'w') as f:
    json.dump({'nodes': nodes, 'edges': edges}, f)

print('saved graph.json')
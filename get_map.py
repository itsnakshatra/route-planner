import osmnx as ox
import json

# a point near KIIT, Bhubaneswar (approximate) and a 5 km radius around it
CENTER = (20.3555, 85.8165)

G = ox.graph_from_point(CENTER, dist=5000, network_type='drive')
print('intersections:', len(G.nodes))
print('road segments:', len(G.edges))

# convert to our own simple structure
nodes = {}
for node_id, data in G.nodes(data=True):
    nodes[node_id] = {'lat': data['y'], 'lon': data['x']}

edges = []
for u, v, data in G.edges(data=True):
    edges.append({'from': u, 'to': v, 'length': data['length']})

with open('graph.json', 'w') as f:
    json.dump({'nodes': nodes, 'edges': edges}, f)

print('saved graph.json')
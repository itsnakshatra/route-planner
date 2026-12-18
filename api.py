import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from graph import load_graph, reverse_graph
from dijkstra import dijkstra
from astar import astar, haversine
from bidirectional import bidirectional

app = FastAPI(title='Route Planner')

# lets a web page on another address call this API (needed for Day 4)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

# load the map once when the server starts, not on every request
coords, adj = load_graph()
radj = reverse_graph(adj)


def nearest_node(lat, lon):
    # snap a clicked map point to the closest intersection
    point = (lat, lon)
    return min(coords, key=lambda n: haversine(coords[n], point))


def run(fn):
    t = time.perf_counter()
    path, dist, explored = fn()
    ms = (time.perf_counter() - t) * 1000
    if path is None:
        return None
    return {
        'distance_km': round(dist / 1000, 3),
        'time_ms': round(ms, 2),
        'nodes_explored': len(explored),
        'path': [list(coords[n]) for n in path],
        'explored': [list(coords[n]) for n in explored],
    }


@app.get('/')
def home():
    return {'status': 'ok', 'intersections': len(coords)}


@app.get('/route')
def route(start_lat: float, start_lon: float, end_lat: float, end_lon: float):
    s = nearest_node(start_lat, start_lon)
    g = nearest_node(end_lat, end_lon)
    if s == g:
        raise HTTPException(status_code=400, detail='Start and end are the same intersection')

    result = {
        'dijkstra': run(lambda: dijkstra(adj, s, g)),
        'astar': run(lambda: astar(adj, coords, s, g)),
        'bidirectional': run(lambda: bidirectional(adj, radj, s, g)),
    }
    if result['dijkstra'] is None:
        raise HTTPException(status_code=404, detail='No driving route between these points')
    return result
@app.get('/roads')
def roads():
    # every road segment once, as [[lat, lon], [lat, lon]] pairs, for drawing the map
    segments = []
    for u, neighbors in adj.items():
        for v in neighbors:
            if v in adj and u in adj[v] and u > v:
                continue   # two-way road, already included from the other end
            a, b = coords[u], coords[v]
            segments.append([[round(a[0], 5), round(a[1], 5)], [round(b[0], 5), round(b[1], 5)]])
    return segments
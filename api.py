import json
import math
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from graph import load_graph, reverse_graph
from dijkstra import dijkstra
from astar import astar, haversine
from bidirectional import bidirectional

app = FastAPI(title='Route Planner')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

# load the map once when the server starts, not on every request
coords, adj = load_graph()
radj = reverse_graph(adj)

lats = [c[0] for c in coords.values()]
lons = [c[1] for c in coords.values()]
BOUNDS = {'south': min(lats), 'west': min(lons), 'north': max(lats), 'east': max(lons)}

# road classes, only used to decide how a road is drawn
MAJOR = {'motorway', 'trunk', 'primary', 'motorway_link', 'trunk_link', 'primary_link'}
MID = {'secondary', 'tertiary', 'secondary_link', 'tertiary_link'}


def load_roads():
    # every road segment once, with a level: 2 = main road, 1 = mid road, 0 = small street
    with open('graph.json') as f:
        data = json.load(f)
    pos = data['nodes']
    seen = set()
    roads = []
    for e in data['edges']:
        key = (min(e['from'], e['to']), max(e['from'], e['to']), round(e['length']))
        if key in seen:
            continue                      # same road, listed from the other direction
        seen.add(key)
        a, b = pos[str(e['from'])], pos[str(e['to'])]
        kind = e.get('type', 'road')
        level = 2 if kind in MAJOR else 1 if kind in MID else 0
        roads.append((level, a['lat'], a['lon'], b['lat'], b['lon']))
    return roads


ROADS = load_roads()

# the browser only animates this many explored points per algorithm
MAX_DRAWN = 2500


def nearest_node(lat, lon):
    # snap a clicked map point to the closest intersection
    point = (lat, lon)
    return min(coords, key=lambda n: haversine(coords[n], point))


def sample(items):
    # keep every k-th item so a huge search still sends a small response
    if len(items) <= MAX_DRAWN:
        return items
    step = math.ceil(len(items) / MAX_DRAWN)
    return items[::step]


def run(fn):
    t = time.perf_counter()
    path, dist, explored = fn()
    ms = (time.perf_counter() - t) * 1000
    if path is None:
        return None
    return {
        'distance_km': round(dist / 1000, 3),
        'time_ms': round(ms, 2),
        'nodes_explored': len(explored),            # the real count
        'path': [list(coords[n]) for n in path],
        'explored': [list(coords[n]) for n in sample(explored)],   # sampled, for the animation
    }


@app.get('/')
def home():
    return {'status': 'ok', 'intersections': len(coords), 'bounds': BOUNDS}


@app.get('/roads')
def roads(south: float, west: float, north: float, east: float, zoom: int = 15):
    # zoomed out: main roads only. zoomed in: everything.
    min_level = 2 if zoom <= 11 else 1 if zoom <= 13 else 0
    major, minor = [], []
    for level, lat1, lon1, lat2, lon2 in ROADS:
        if level < min_level:
            continue
        # skip segments that lie completely outside the view
        if max(lat1, lat2) < south or min(lat1, lat2) > north:
            continue
        if max(lon1, lon2) < west or min(lon1, lon2) > east:
            continue
        segment = [[lat1, lon1], [lat2, lon2]]
        (major if level == 2 else minor).append(segment)
    return {'major': major, 'minor': minor}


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
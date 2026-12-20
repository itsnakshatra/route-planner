# Route Planner

Shortest-path search on real OpenStreetMap roads of Bhubaneswar. I wrote Dijkstra, A* and bidirectional search from scratch in Python, then built a small map page to watch them work side by side.

![screenshot](docs/screenshot.png)

**Live demo:** https://route-planner-web-chi.vercel.app

The server is on a free plan and sleeps when idle, so the first load can take about a minute.

## What it does

Click two points on the map. The API snaps them to the nearest intersections, runs all three algorithms, and the page replays how each one explored the road network. The panels draw the same number of nodes per frame, so the algorithm that explores less finishes first.

## Results

Tested on the Bhubaneswar road network (18,612 intersections, 46,991 road segments), over 200 random routes:

| Algorithm | Avg nodes explored | Avg time |
|---|---|---|
| Dijkstra | 10,047 | 31.9 ms |
| A* | 2,812 | 18.2 ms |
| Bidirectional | 6,227 | 23.4 ms |

All three returned the same shortest distance on all 200 routes, which is how I checked my A* and bidirectional code was correct.

A* explored 72% fewer nodes than Dijkstra and was 43% faster. By route length (40 routes each), its saving was 79%, 77%, 80% and 75% for routes of 0-1, 1-2, 2-3 and 3+ km, so it stays roughly constant as routes get longer, while the absolute work keeps growing: Dijkstra goes from about 120 nodes on short routes to about 8,800 on long ones.

On my first, smaller map (5,200 intersections around the campus) A* looked weaker on the longest routes (67%). I guessed long routes wander further from the straight line, but the city-wide numbers don't support that. It was probably an edge effect of the small map. I haven't tested that.

Time improves less than node count because A* does a distance calculation for every neighbour it looks at.

## How it's built

- `get_map.py` downloads the drivable roads with OSMnx and saves `graph.json`
- `graph.py`, `dijkstra.py`, `astar.py`, `bidirectional.py` are the algorithms, written by me. OSMnx is only used for the download.
- `compare.py` and `stats.py` are the benchmarks
- `api.py` is a FastAPI backend with `/route` and `/roads`
- `index.html` is a Leaflet page that draws the roads straight from the API, with no map tiles

## Run it

```
pip install osmnx fastapi uvicorn
python get_map.py
uvicorn api:app --reload
```

Then open `index.html` in a browser.

## Limits

- It uses road length only, no traffic, speed limits or turn costs
- Bidirectional search here is the Dijkstra version, not bidirectional A*
- The map only covers the area around the campus
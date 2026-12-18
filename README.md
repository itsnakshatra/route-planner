# Route Planner

Shortest-path search on real OpenStreetMap roads around KIIT, Bhubaneswar. I wrote Dijkstra, A* and bidirectional search from scratch in Python, then built a small map page to watch them work side by side.

![screenshot](docs/screenshot.png)

## What it does

Click two points on the map. The API snaps them to the nearest intersections, runs all three algorithms, and the page replays how each one explored the road network. The panels draw the same number of nodes per frame, so the algorithm that explores less finishes first.

## Results

Tested on 5,236 intersections and 13,075 road segments, over 200 random routes:

| Algorithm | Avg nodes explored | Avg time |
|---|---|---|
| Dijkstra | 2,646 | 4.3 ms |
| A* | 878 | 3.0 ms |
| Bidirectional | 1,807 | 3.5 ms |

All three returned the same shortest distance on all 200 routes, which is how I checked my A* and bidirectional code was correct.

By route length (40 routes each), A* explored 76%, 78%, 75% and 67% fewer nodes than Dijkstra for routes of 0-1, 1-2, 2-3 and 3+ km. I expected the gap to grow with distance. It didn't, it got a bit smaller on the longest routes. I haven't proven why, my guess is that long real routes wander further from the straight line, so the straight-line hint helps less.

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
# Route Planner

Shortest-path search on the real OpenStreetMap road network of Bhubaneswar. I wrote Dijkstra, A* and bidirectional search from scratch in Python, then built a small map page to watch them work side by side.

![screenshot](docs/screenshot.png)

**Live demo:** https://route-planner-web-chi.vercel.app

The server is on a free plan and sleeps when idle, so the first load can take about a minute.

## What it does

Click two points on the map. The API snaps them to the nearest intersections, runs all three algorithms, and the page replays how each one explored the road network. The panels advance by the same number of real nodes per frame, so the algorithm that explores less finishes first.

The animation draws a sample of the explored nodes (at most 2,500 per algorithm, so the browser stays fast). The node counts shown are exact.

## Results

Tested on the Bhubaneswar road network (18,612 intersections, 46,991 road segments), over 200 random routes:

| Algorithm | Avg nodes explored | Avg time |
|---|---|---|
| Dijkstra | 10,047 | 31.9 ms |
| A* | 2,812 | 18.2 ms |
| Bidirectional | 6,227 | 23.4 ms |

All three returned the same shortest distance on all 200 routes, which is how I checked my A* and bidirectional code was correct.

A* explored 72% fewer nodes than Dijkstra and was 43% faster. Broken down by route length (40 routes each, average nodes explored):

| Route length | Dijkstra | A* | Bidirectional | A* saves |
|---|---|---|---|---|
| 0-1 km | 117 | 25 | 65 | 79% |
| 1-3 km | 947 | 211 | 496 | 78% |
| 3-6 km | 3,914 | 755 | 2,074 | 81% |
| 6-10 km | 9,704 | 2,017 | 5,607 | 79% |
| 10+ km | 13,918 | 4,130 | 9,467 | 70% |

A*'s saving holds at around 80% up to 10 km and drops to 70% on the longest routes. Bidirectional search shows the same drop (44% down to 32%), and the same dip appeared on my first, smaller map of 5,200 intersections. I first put it down to the edge of that small map, but the city-wide results don't support that, so I don't know the cause. My guess is that on very long routes Dijkstra ends up covering most of the graph, so its count stops growing while A*'s keeps climbing. I haven't tested that.

Time improves less than node count because A* does a distance calculation for every neighbour it looks at.

The timings above come from my laptop. The live demo runs on a small shared CPU, so the milliseconds it shows will be higher. The node counts are the same.

## How it's built

- `get_map.py` downloads the drivable roads with OSMnx and saves `graph.json` (with each road's type)
- `graph.py`, `dijkstra.py`, `astar.py`, `bidirectional.py` are the algorithms, written by me. OSMnx is only used for the download.
- `compare.py` and `stats.py` are the benchmarks
- `api.py` is a FastAPI backend: `/route` runs the three algorithms, `/roads` returns only the roads inside the current map view (main roads when zoomed out, every street when zoomed in)
- `web/index.html` is a Leaflet page that draws the roads from the API instead of using map tiles
- The API runs on Render and the page on Vercel, both on free plans

## Run it

```
pip install fastapi uvicorn
uvicorn api:app --reload
```

Then open `web/index.html` in a browser. `graph.json` is already in the repo.

To download the map again, or to try another city, install OSMnx (`pip install osmnx`), change `PLACE` in `get_map.py`, and run `python get_map.py`.

To rerun the benchmarks: `python compare.py` and `python stats.py`.

## Limits

- It uses road length only, no traffic, speed limits or turn costs
- Bidirectional search here is the Dijkstra version, not bidirectional A*
- The map covers Bhubaneswar's city limits only
- Roads are drawn as straight lines between intersections, so curved roads look a little cut off. The routing itself uses the real road lengths.
- Searches run in memory in Python, which is fine for a city but would not scale to a whole state without preprocessing such as contraction hierarchies
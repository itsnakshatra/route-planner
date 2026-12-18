import heapq
import math

def haversine(a, b):
    # straight-line distance in meters between two (lat, lon) points on Earth
    R = 6371000
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(h))

def astar(adj, coords, start, goal):
    g = {start: 0}                      # real distance from start
    came_from = {}
    goal_pos = coords[goal]
    heap = [(haversine(coords[start], goal_pos), start)]   # (g + h, node)
    visited = set()
    explored = []

    while heap:
        _, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        explored.append(u)

        if u == goal:
            break

        for v, w in adj[u].items():
            new_g = g[u] + w
            if new_g < g.get(v, float('inf')):
                g[v] = new_g
                came_from[v] = u
                h = haversine(coords[v], goal_pos)     # the hint
                heapq.heappush(heap, (new_g + h, v))

    if goal not in visited:
        return None, None, explored

    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()
    return path, g[goal], explored
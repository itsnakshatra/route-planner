import heapq

def dijkstra(adj, start, goal):
    dist = {start: 0}        # best known distance to each node
    came_from = {}           # who we reached each node from (to rebuild the route)
    heap = [(0, start)]      # priority queue of (distance so far, node)
    visited = set()
    explored = []            # order in which nodes were finalized (for animation later)

    while heap:
        d, u = heapq.heappop(heap)
        if u in visited:
            continue         # stale entry, we already found a shorter way here
        visited.add(u)
        explored.append(u)

        if u == goal:
            break

        for v, w in adj[u].items():
            new_d = d + w
            if new_d < dist.get(v, float('inf')):
                dist[v] = new_d
                came_from[v] = u
                heapq.heappush(heap, (new_d, v))

    if goal not in visited:
        return None, None, explored   # no route exists

    # walk backwards from goal to start to build the path
    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()

    return path, dist[goal], explored
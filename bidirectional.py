import heapq

def bidirectional(adj, radj, start, goal):
    if start == goal:
        return [start], 0, [start]

    dist_f, dist_b = {start: 0}, {goal: 0}
    prev_f, prev_b = {}, {}
    heap_f, heap_b = [(0, start)], [(0, goal)]
    done_f, done_b = set(), set()
    explored = []
    best, meet = float('inf'), None      # best full route found so far, and where the two searches met

    while heap_f and heap_b:
        # stop once no unfinished route can beat the best one we already have
        if heap_f[0][0] + heap_b[0][0] >= best:
            break

        if heap_f[0][0] <= heap_b[0][0]:
            # expand the forward search
            d, u = heapq.heappop(heap_f)
            if u in done_f:
                continue
            done_f.add(u)
            explored.append(u)
            for v, w in adj[u].items():
                nd = d + w
                if nd < dist_f.get(v, float('inf')):
                    dist_f[v] = nd
                    prev_f[v] = u
                    heapq.heappush(heap_f, (nd, v))
                if v in dist_b and nd + dist_b[v] < best:
                    best, meet = nd + dist_b[v], v
        else:
            # expand the backward search (using flipped roads)
            d, u = heapq.heappop(heap_b)
            if u in done_b:
                continue
            done_b.add(u)
            explored.append(u)
            for v, w in radj[u].items():
                nd = d + w
                if nd < dist_b.get(v, float('inf')):
                    dist_b[v] = nd
                    prev_b[v] = u
                    heapq.heappush(heap_b, (nd, v))
                if v in dist_f and nd + dist_f[v] < best:
                    best, meet = nd + dist_f[v], v

    if meet is None:
        return None, None, explored

    # first half: start -> meeting point
    path = [meet]
    while path[-1] != start:
        path.append(prev_f[path[-1]])
    path.reverse()
    # second half: meeting point -> goal
    node = meet
    while node != goal:
        node = prev_b[node]
        path.append(node)

    return path, best, explored
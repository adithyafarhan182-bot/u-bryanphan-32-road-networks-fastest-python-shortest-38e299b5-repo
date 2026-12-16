from itertools import islice
from os import environ, listdir
from _heapq import heappop, heappush

INF = 1 << 62


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    # Sequential int stream: no 100k-element list is ever built.
    it = map(int, data.split())
    out = []
    for _ in range(next(it)):
        n = next(it)
        m = next(it)
        s = next(it)
        hubs = [next(it) for _ in range(s)]
        adj = [[] for _ in range(n)]
        edges = islice(it, 3 * m)
        if m > 2 * n * n:
            # Dense small map: most roads are parallel duplicates, so keep
            # only the cheapest road per ordered pair in a matrix, then
            # expand the survivors into adjacency lists.
            mat = [[1048576] * n for _ in range(n)]
            for u, v, w in zip(edges, edges, edges):
                row = mat[u]
                if w < row[v] and u != v:
                    row[v] = w
            for u, row in enumerate(mat):
                a = adj[u]
                for v, w in enumerate(row):
                    if w < 1048576:
                        a.append((v << 20) | w)
            max_w = 99
        else:
            max_w = 0
            for u, v, w in zip(edges, edges, edges):
                adj[u].append((v << 20) | w)
                if w > max_w:
                    max_w = w
        count = 0
        total = 0
        if max_w == 0:
            # Every road is free: plain reachability, all distances 0.
            seen = bytearray(n)
            stack = []
            for h in hubs:
                seen[h] = 1
                stack.append(h)
            while stack:
                u = stack.pop()
                count += 1
                for p in adj[u]:
                    v = p >> 20
                    if not seen[v]:
                        seen[v] = 1
                        stack.append(v)
            out.append(f"{count} 0")
            continue
        dist = [INF] * n
        if max_w <= 5:
            # Dial's algorithm: ring of max_w+1 buckets, no heap at all.
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            cur = 0
            ci = 0
            remaining = s
            while remaining and count < n:
                b = buckets[ci]
                if not b:
                    cur += 1
                    ci += 1
                    if ci == width:
                        ci = 0
                    continue
                while b:
                    u = b.pop()
                    remaining -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    if count == n:
                        break
                    for p in adj[u]:
                        v = p >> 20
                        w = p & 1048575
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            idx = ci + w
                            if idx >= width:
                                idx -= width
                            buckets[idx].append(v)
                            remaining += 1
                cur += 1
                ci += 1
                if ci == width:
                    ci = 0
            out.append(f"{count} {total}")
            continue
        # Multi-source Dijkstra. Adjacency entries pack (v, w) as
        # v << 20 | w and heap entries pack (dist, node) as
        # dist << 13 | node, so the inner loop allocates no tuples.
        hubs.sort()  # ascending zero-distance entries form a valid heap
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        push = heappush
        pop = heappop
        while heap:
            e = pop(heap)
            d = e >> 13
            u = e & 8191
            if d != dist[u]:
                continue
            count += 1
            total += d
            if count == n:
                break
            for p in adj[u]:
                v = p >> 20
                nd = d + (p & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    stem = name[:-3] if name.endswith(".in") else name
    with open(out_dir + "/" + stem + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()

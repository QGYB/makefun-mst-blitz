import os
from itertools import compress, repeat
from operator import eq, itemgetter, le, lshift, ne, or_


def star_weight(n, left, right, weights, center):
    missing = 1 << 62
    spokes = [missing] * n
    other = [missing] * n
    for u, v, weight in zip(left, right, weights):
        if u == center:
            if weight < spokes[v]:
                spokes[v] = weight
        elif v == center:
            if weight < spokes[u]:
                spokes[u] = weight
        elif u != v:
            if weight < other[u]:
                other[u] = weight
            if weight < other[v]:
                other[v] = weight
    spokes[center] = 0
    # Each leaf's cheapest spoke must be a minimum edge across its cut.
    if missing in spokes or not all(map(le, spokes, other)):
        return None
    return sum(spokes)


def kruskal(n, batches):
    # Roots hold negative component sizes. Other entries hold parent indices.
    parent = [-1] * n
    remaining = n - 1
    total = 0
    for batch in batches(parent):
        for u, v, weight in batch:
            while (up := parent[u]) >= 0:
                if (grandparent := parent[up]) < 0:
                    u, up = up, grandparent
                    break
                parent[u] = u = grandparent
            while (vp := parent[v]) >= 0:
                if (grandparent := parent[vp]) < 0:
                    v, vp = vp, grandparent
                    break
                parent[v] = v = grandparent
            if u == v:
                continue
            if up > vp:
                u, v = v, u
            parent[u] = up + vp
            parent[v] = u
            total += weight
            remaining -= 1
            if remaining == 0:
                return total
    return -1


def ordered_edges(edges):
    edges.sort(key=itemgetter(2))
    return lambda parent: (edges,)


def packed_kruskal(n, left, right, weights):
    # Each endpoint fits in 16 bits, so the weight controls the sort order.
    endpoints = map(or_, map(lshift, map(int, left), repeat(16)), map(int, right))
    edges = list(map(or_, map(lshift, map(int, weights), repeat(32)), endpoints))
    edges.sort()
    parent = [-1] * n
    remaining = n - 1
    total = 0
    for edge in edges:
        u = (edge >> 16) & 65535
        v = edge & 65535
        while (up := parent[u]) >= 0:
            if (grandparent := parent[up]) < 0:
                u, up = up, grandparent
                break
            parent[u] = u = grandparent
        while (vp := parent[v]) >= 0:
            if (grandparent := parent[vp]) < 0:
                v, vp = vp, grandparent
                break
            parent[v] = v = grandparent
        if u == v:
            continue
        if up > vp:
            u, v = v, u
        parent[u] = up + vp
        parent[v] = u
        total += edge >> 32
        remaining -= 1
        if remaining == 0:
            return total
    return -1


def cheapest_attachment(vertex, left, right, weights):
    best = 1 << 62
    neighbor = -1
    for ends, opposite in ((left, right), (right, left)):
        index = 0
        while True:
            try:
                index = ends.index(vertex, index)
            except ValueError:
                break
            other = opposite[index]
            if other != vertex:
                weight = int(weights[index])
                if weight < best:
                    best = weight
                    neighbor = other
            index += 1
    if neighbor != -1:
        yield vertex, neighbor, best


def dense_batches(n, left, right, weights):
    labels = [str(u).encode() for u in range(n)]
    vertex = dict(zip(labels, range(n))).__getitem__
    sample = sorted(map(len, weights[::64]))
    # Round the sampled quantile down to a complete decimal-width bucket.
    cutoff = max(1, sample[len(sample) // 32] - 1)

    def batches(parent):
        light = [(vertex(u), vertex(v), int(w)) for u, v, w in
                 compress(zip(left, right, weights), map(cutoff.__ge__, map(len, weights)))]
        light.sort(key=itemgetter(2))
        yield light
        if 1 - n in parent:
            isolate = parent.index(-1)
            for _, neighbor, weight in cheapest_attachment(labels[isolate], left, right, weights):
                yield ((isolate, vertex(neighbor), weight),)
            return
        roots = {}
        for u, label in enumerate(labels):
            while (ancestor := parent[u]) >= 0:
                u = ancestor
            roots[label] = u
        component = roots.__getitem__
        crossing = map(ne, map(component, left), map(component, right))
        heavy = [(vertex(u), vertex(v), int(w)) for u, v, w in
                 compress(zip(left, right, weights), crossing)]
        heavy.sort(key=itemgetter(2))
        yield heavy
    return batches


def split_edges(left, right, weights):
    def batches(parent):
        zeros = bytes(map(b"0".__eq__, weights))
        yield compress(zip(left, right, repeat(0)), zeros)
        # Every edge processed in the first batch now has both ends in one component.
        components = list(range(len(parent)))
        for u in range(len(parent)):
            v = u
            while (ancestor := parent[v]) >= 0:
                v = ancestor
            components[u] = v
            if u != v:
                parent[u] = v
        nonzero = zeros.translate(b"\x01" + bytes(255))
        candidates = compress(zip(left, right, weights), nonzero)
        heavy = [(u, v, int(weight)) for u, v, weight in candidates
                 if components[u] != components[v]]
        heavy.sort(key=itemgetter(2))
        yield heavy
    return batches


def digit_kruskal(n, left, right, digits, distinct):
    parent = list(range(n))
    size = [1] * n
    remaining = n - 1
    total = 0
    for digit in sorted(distinct):
        table = bytearray(256)
        table[digit] = 1
        weight = digit - 48
        mask = digits.translate(table)
        # Convert only endpoints in this bucket and stop as soon as the tree
        # is complete, including when that happens partway through a bucket.
        for u, v in zip(map(int, compress(left, mask)), map(int, compress(right, mask))):
            a, b = parent[u], parent[v]
            if a == b:
                continue
            while (p := parent[a]) != a:
                parent[u] = a = p
                u = a
            while (p := parent[b]) != b:
                parent[v] = b = p
                v = b
            if a != b:
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
                total += weight
                remaining -= 1
                if not remaining:
                    return total
    return -1


def lightest_parallel_edges(tokens):
    lightest = {}
    numbers = iter(tokens)
    for u, v, weight in zip(numbers, numbers, numbers):
        if u == v:
            continue
        # Opposite orientations can remain separate. Kruskal handles them.
        pair = (u, v)
        previous = lightest.get(pair)
        if previous is None or (
            (width := len(weight)) < (previous_width := len(previous))
            or (width == previous_width and weight < previous)
        ):
            lightest[pair] = weight
    return [(int(u), int(v), int(weight)) for (u, v), weight in lightest.items()]


def parallel_tree_weight(n, tokens):
    parents = {}
    lightest = {}
    numbers = iter(tokens)
    for u, v, weight in zip(numbers, numbers, numbers):
        if u == v:
            continue
        if parents.setdefault(v, u) != u:
            return None
        previous = lightest.get(v)
        if previous is None or (
            (width := len(weight)) < (previous_width := len(previous))
            or (width == previous_width and weight < previous)
        ):
            lightest[v] = weight
    if len(parents) != n - 1:
        return None
    # Each nonzero vertex has exactly one predecessor and the labels
    # decrease along parent links, so all vertices reach zero.
    for v, u in parents.items():
        if len(u) > len(v) or (len(u) == len(v) and u >= v):
            return None
    return sum(map(int, lightest.values()))


def connected(n, left, right):
    parent = list(range(n))
    size = [1] * n
    remaining = n - 1
    for u, v in zip(left, right):
        while (next_u := parent[u]) != u:
            parent[u] = u = parent[next_u]
        while (next_v := parent[v]) != v:
            parent[v] = v = parent[next_v]
        if u != v:
            if size[u] < size[v]:
                u, v = v, u
            parent[v] = u
            size[u] += size[v]
            remaining -= 1
            if not remaining:
                return True
    return False


def minimum_weight(n, m, tokens):
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    sample_weights = tokens[2:192:3]
    if n <= 512 and m >= 32 * n:
        return kruskal(n, dense_batches(n, tokens[::3], tokens[1::3], tokens[2::3]))
    if sample_weights.count(b"0") >= 16:
        left = list(map(int, tokens[::3]))
        right = list(map(int, tokens[1::3]))
        weights = tokens[2::3]
        del tokens
        return kruskal(n, split_edges(left, right, weights))

    if m >= 256:
        sample_left = tokens[:192:3]
        sample_right = tokens[1:192:3]
        sample = sample_left + sample_right
        vertices = set(sample)
        if len(vertices) <= len(sample) - 19:
            center = max(vertices, key=sample.count)
            if sample.count(center) >= 20:
                left = list(map(int, tokens[::3]))
                right = list(map(int, tokens[1::3]))
                weights = list(map(int, tokens[2::3]))
                del tokens
                answer = star_weight(n, left, right, weights, int(center))
                if answer is not None:
                    return answer
                return kruskal(n, ordered_edges(list(zip(left, right, weights))))

        if 4 * m <= 5 * n:
            middle = n // 2
            if all((int(u) < middle) == (int(v) < middle) for u, v in zip(sample_left, sample_right)):
                side = ([0] * middle + [1] * (n - middle)).__getitem__
                left = map(side, map(int, tokens[::3]))
                right = map(side, map(int, tokens[1::3]))
                if all(map(eq, left, right)):
                    return -1
                del left, right

        if 4 * m <= 5 * n and sum(len(weight) <= 12 for weight in sample_weights) >= 32:
            left = list(map(int, tokens[::3]))
            right = list(map(int, tokens[1::3]))
            if not connected(n, left, right):
                return -1
            edges = list(zip(left, right, map(int, tokens[2::3])))
            del tokens, left, right
            return kruskal(n, ordered_edges(edges))

        if all(len(weight) == 1 for weight in sample_weights):
            digits = b"".join(tokens[2::3])
            if len(digits) == m:
                distinct = set(digits)
                if len(distinct) <= 4:
                    return digit_kruskal(n, tokens[::3], tokens[1::3], digits, distinct)

        has_loops = any(u == v for u, v in zip(sample_left, sample_right))
        if has_loops and m >= 2 * n:
            if all(len(u) < len(v) or (len(u) == len(v) and u <= v)
                   for u, v in zip(sample_left, sample_right)):
                answer = parallel_tree_weight(n, tokens)
                if answer is not None:
                    return answer
            edges = lightest_parallel_edges(tokens)
            del tokens
            if len(edges) < n - 1:
                return -1
            if len(edges) == n - 1:
                return kruskal(n, lambda parent: (edges,))
            return kruskal(n, ordered_edges(edges))
        if not has_loops and 5 * m >= 12 * n and m < 4 * n:
            # Canonical decimal spelling makes token equality vertex equality.
            left = tokens[::3]
            right = tokens[1::3]
            seen = set(left)
            seen.update(right)
            if len(seen) < n:
                return -1
            del seen
            weights = tokens[2::3]
            del tokens
            return packed_kruskal(n, left, right, weights)
    left, right, weights = tokens[::3], tokens[1::3], tokens[2::3]

    del tokens
    return packed_kruskal(n, left, right, weights)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as source:
        n, m = map(int, source.readline().split())
        answer = minimum_weight(n, m, source.read().split())
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "w", encoding="ascii") as output:
        output.write(f"{answer}\n")


if __name__ == "__main__":
    main()

import os
from itertools import chain, compress, repeat
from operator import itemgetter, ne


def star_weight(n, edges, center):
    spokes = [1 << 62] * n
    for u, v, weight in edges:
        if u == center:
            if weight < spokes[v]:
                spokes[v] = weight
        elif v == center and weight < spokes[u]:
            spokes[u] = weight
    spokes[center] = 0
    if max(spokes) == 1 << 62:
        return None
    for u, v, weight in edges:
        if u != center and v != center and u != v:
            if weight < spokes[u] or weight < spokes[v]:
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
            if opposite[index] != vertex and weights[index] < best:
                best = weights[index]
                neighbor = opposite[index]
            index += 1
    if neighbor != -1:
        yield vertex, neighbor, best


def split_edges(left, right, weights, cutoff):
    def batches(parent):
        if cutoff is None:
            yield compress(zip(left, right, repeat(0)), map(b"0".__eq__, weights))
        else:
            light = list(compress(zip(left, right, weights), map(cutoff.__ge__, weights)))
            light.sort(key=itemgetter(2))
            yield light
            if 1 - len(parent) in parent:
                yield cheapest_attachment(parent.index(-1), left, right, weights)
                return
        # Every edge processed in the first batch now has both ends in one component.
        components = list(range(len(parent)))
        for u in range(len(parent)):
            v = u
            while (ancestor := parent[v]) >= 0:
                v = ancestor
            components[u] = v
            if u != v:
                parent[u] = v
        component = components.__getitem__
        crossing = map(ne, map(component, left), map(component, right))
        candidates = compress(zip(left, right, weights), crossing)
        if cutoff is None:
            heavy = [(u, v, int(weight)) for u, v, weight in candidates]
        else:
            heavy = list(candidates)
        heavy.sort(key=itemgetter(2))
        yield heavy
    return batches


def digit_batches(left, right, digits, distinct):
    def batches(parent):
        for digit in sorted(distinct):
            table = bytearray(256)
            table[digit] = 1
            yield compress(zip(left, right, repeat(digit - 48)), digits.translate(table))
    return batches


def lightest_parallel_edges(tokens):
    lightest = {}
    numbers = iter(tokens)
    for u, v, weight in zip(numbers, numbers, numbers):
        if u == v:
            continue
        pair = (u, v) if u < v else (v, u)
        previous = lightest.get(pair)
        if previous is None or len(weight) < len(previous):
            lightest[pair] = weight
        elif len(weight) == len(previous) and weight < previous:
            lightest[pair] = weight
    return [(int(u), int(v), int(weight)) for (u, v), weight in lightest.items()]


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
    dense = n <= 512 and m >= 32 * n
    if dense or sample_weights.count(b"0") >= 16:
        if dense:
            vertex = {str(u).encode(): u for u in range(n)}.__getitem__
        else:
            vertex = int
        left = list(map(vertex, tokens[::3]))
        right = list(map(vertex, tokens[1::3]))
        weights = tokens[2::3]
        del tokens
        cutoff = None
        if dense:
            weights = list(map(int, weights))
            sample = sorted(weights[::64])
            cutoff = sample[len(sample) // 32]
        return kruskal(n, split_edges(left, right, weights, cutoff))

    if m >= 256:
        sample_left = tokens[:192:3]
        sample_right = tokens[1:192:3]
        sample = sample_left + sample_right
        vertices = set(sample)
        if len(vertices) <= len(sample) - 19:
            center = max(vertices, key=sample.count)
            if sample.count(center) >= 20:
                numbers = map(int, tokens)
                edges = list(zip(numbers, numbers, numbers))
                answer = star_weight(n, edges, int(center))
                if answer is not None:
                    return answer
                return kruskal(n, ordered_edges(edges))

        if 4 * m <= 5 * n:
            middle = n // 2
            if all((int(u) < middle) == (int(v) < middle) for u, v in zip(sample_left, sample_right)):
                endpoints = map(int, chain.from_iterable(zip(tokens[::3], tokens[1::3])))
                if all((u < middle) == (v < middle) for u, v in zip(endpoints, endpoints)):
                    return -1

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
                    left = list(map(int, tokens[::3]))
                    right = list(map(int, tokens[1::3]))
                    return kruskal(n, digit_batches(left, right, digits, distinct))

        has_loops = any(u == v for u, v in zip(sample_left, sample_right))
        if has_loops and m >= 2 * n:
            edges = lightest_parallel_edges(tokens)
            del tokens
            if len(edges) < n - 1:
                return -1
            if len(edges) == n - 1:
                return kruskal(n, lambda parent: (edges,))
            return kruskal(n, ordered_edges(edges))
        if not has_loops and 5 * m >= 12 * n and m < 4 * n:
            # Canonical decimal spelling makes token equality vertex equality.
            seen = set(tokens[::3])
            seen.update(tokens[1::3])
            if len(seen) < n:
                return -1
            del seen
    numbers = map(int, tokens)
    edges = list(zip(numbers, numbers, numbers))

    del tokens
    return kruskal(n, ordered_edges(edges))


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

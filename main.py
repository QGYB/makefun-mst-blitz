import os
from operator import itemgetter


def dense_minimum_weight(n, numbers):
    from heapq import heappop, heappush

    infinity = 1 << 62
    matrix = [[infinity] * n for _ in range(n)]
    for u, v, weight in zip(numbers, numbers, numbers):
        if weight < matrix[u][v]:
            matrix[u][v] = matrix[v][u] = weight

    distance = [infinity] * n
    distance[0] = 0
    queue = [(0, 0)]
    total = 0
    remaining = n
    while queue:
        weight, u = heappop(queue)
        if distance[u] != weight:
            continue
        total += weight
        remaining -= 1
        if remaining == 0:
            return total
        # All input weights are nonnegative. A settled vertex cannot improve.
        distance[u] = -1
        for v, weight in enumerate(matrix[u]):
            if weight < distance[v]:
                distance[v] = weight
                heappush(queue, (weight, v))
    return -1


def minimum_weight(n, m, numbers):
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    if n <= 512 and m >= 32 * n:
        return dense_minimum_weight(n, numbers)

    edges = list(zip(numbers, numbers, numbers))
    edges.sort(key=itemgetter(2))

    parent = list(range(n))
    size = [1] * n
    remaining = n - 1
    total = 0
    for u, v, weight in edges:
        if u == v:
            continue
        while parent[u] != u:
            parent[u] = u = parent[parent[u]]
        while parent[v] != v:
            parent[v] = v = parent[parent[v]]
        if u == v:
            continue
        if size[u] < size[v]:
            u, v = v, u
        parent[v] = u
        size[u] += size[v]
        total += weight
        remaining -= 1
        if remaining == 0:
            return total
    return -1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as source:
        numbers = map(int, source.read().split())
    n, m = next(numbers), next(numbers)
    answer = minimum_weight(n, m, numbers)
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "w", encoding="ascii") as output:
        output.write(f"{answer}\n")


if __name__ == "__main__":
    main()

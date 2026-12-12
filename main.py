import os

# For larger inputs the C JSON scanner parses a flat list of ints faster
# than split+map(int). Importing the json package costs several ms (it pulls
# in re), but its C scanner alone (_json, always shipped with CPython's
# standard library) imports in well under a ms, so the scanner pays off from
# roughly 100 KB up; small inputs skip the import entirely. The format is
# plain decimals separated by one space, LF per line, so turning spaces and
# LFs into commas yields a valid JSON array body.
COMMA_TABLE = bytes(44 if c in b" \n" else c for c in range(256))


class _ScanContext:
    # The attribute set _json.make_scanner reads off its context object.
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = int
    strict = True
    memo = {}


def parse_ints(data):
    if len(data) > 120000:
        from _json import make_scanner

        body = data.translate(COMMA_TABLE)
        if body.endswith(b","):
            body = body[:-1]
        return make_scanner(_ScanContext())("[" + body.decode() + "]", 0)[0]
    return list(map(int, data.split()))


# Kruskal: each edge is packed into one int, (weight << 32) | (u << 16) | v
# (u, v < 50000 < 2**16), so ordering edges compares plain ints instead of
# tuples. Edges are scanned in weight order with an inline union-find (path
# halving + union by size) until the tree is complete.
#
# Ordering is adaptive. Sorting 100k packed edges costs far more than
# heapifying them, and on a dense graph (many edges, few vertices) the tree
# is usually complete after scanning only a few times need-many of the
# lightest edges, so heap-pop order wins there. But popping is per-edge
# Python-level work: if the tree is still incomplete after 6 * need pops
# (a disconnected graph, or light edges concentrated in one component),
# the remaining edges are sorted and scanned the plain way, bounding the
# heap detour's overhead. Sparse graphs sort directly. Self-loops can never
# join a tree; they are filtered while building only in the dense case,
# where a flood of light self-loops would otherwise burn the pop budget --
# in the sparse case the per-edge check costs more than it saves.
def solve(data):
    nums = parse_ints(data)
    n, m = nums[0], nums[1]
    if n == 1:
        return "0\n"
    need = n - 1
    if m < need:
        return "-1\n"
    # One iterator zipped with itself walks the edge triples without copying
    # three strided slices of nums first.
    edge_nums = iter(nums[2:])
    triples = zip(edge_nums, edge_nums, edge_nums)
    if m > 32 * need:
        edges = [(w << 32) | (u << 16) | v for u, v, w in triples if u != v]
    else:
        edges = [(w << 32) | (u << 16) | v for u, v, w in triples]
    del nums

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0

    def scan(edge_iter, parent=parent, size=size):
        # parent/size bound as defaults so the inner loop reads locals, not
        # closure cells. Returns True once the tree is complete.
        nonlocal total, taken
        for edge in edge_iter:
            u = (edge >> 16) & 65535
            v = edge & 65535
            # find(u) with path halving
            x = u
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            ru = x
            x = v
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            if ru == x:
                continue
            if size[ru] < size[x]:
                ru, x = x, ru
            parent[x] = ru
            size[ru] += size[x]
            total += edge >> 32
            taken += 1
            if taken == need:
                return True
        return False

    if len(edges) > 32 * need:
        # Imported here so sparse and small inputs never pay for heapq.
        from heapq import heapify, heappop

        heapify(edges)
        pop = heappop
        limit = 6 * need
        pops = 0

        def lightest():
            nonlocal pops
            while edges and pops < limit:
                pops += 1
                yield pop(edges)

        if scan(lightest()):
            return str(total) + "\n"
        edges.sort()
    else:
        edges.sort()
    if scan(edges):
        return str(total) + "\n"
    return "-1\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as fh:
        data = fh.read()
    out = solve(data)
    stem = name[:-3] if name.endswith(".in") else name
    with open(out_dir + "/" + stem + ".out", "w") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()

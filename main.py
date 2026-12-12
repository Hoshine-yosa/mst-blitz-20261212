import os

# For large inputs the C JSON scanner parses a flat list of ints faster than
# split+map(int), by more than the import costs; small inputs skip the import.
# The format is plain decimals separated by one space, LF per line, so
# turning spaces and LFs into commas yields a valid JSON array body.
COMMA_TABLE = bytes(44 if c in b" \n" else c for c in range(256))


def parse_ints(data):
    if len(data) > 900000:
        from json import loads

        body = data.translate(COMMA_TABLE)
        if body.endswith(b","):
            body = body[:-1]
        return loads(b"[" + body + b"]")
    return list(map(int, data.split()))


# Kruskal: each edge is packed into one int, (weight << 32) | (u << 16) | v
# (u, v < 50000 < 2**16), so the sort compares plain ints instead of tuples.
# The sorted edges are scanned with an inline union-find (path halving +
# union by size) until the tree is complete.
def solve(data):
    nums = parse_ints(data)
    n, m = nums[0], nums[1]
    if n == 1:
        return "0\n"
    if m < n - 1:
        return "-1\n"
    edges = [
        (w << 32) | (u << 16) | v
        for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3])
    ]
    del nums
    edges.sort()

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for edge in edges:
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

import os


def solve(u, masks):
    full = (1 << u) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop empty/duplicate subsets, then any subset contained in another:
    # a contained subset can always be swapped for its container.
    uniq = sorted(set(masks) - {0}, key=int.bit_count, reverse=True)
    kept = []
    for m in uniq:
        for k in kept:
            if m | k == k:
                break
        else:
            kept.append(m)
    masks = kept
    if masks[0] == full:
        return 1
    sizes = [m.bit_count() for m in masks]

    # Relabel elements by (degree, conflict size) ascending, so the
    # lowest set bit of an uncovered mask is a good branching element
    # and greedy packing in bit order picks hard elements first.
    deg = [0] * u
    elem_subs0 = [[] for _ in range(u)]
    for m in masks:
        mm = m
        while mm:
            b = mm & -mm
            e = b.bit_length() - 1
            deg[e] += 1
            elem_subs0[e].append(m)
            mm ^= b
    conf_sz = []
    for subs in elem_subs0:
        c = 0
        for m in subs:
            c |= m
        conf_sz.append(c.bit_count())
    order = sorted(range(u), key=lambda e: (deg[e], conf_sz[e]))
    newbit = [0] * u
    for i, e in enumerate(order):
        newbit[e] = 1 << i
    pmasks = []
    for m in masks:
        nm = 0
        mm = m
        while mm:
            b = mm & -mm
            nm |= newbit[b.bit_length() - 1]
            mm ^= b
        pmasks.append(nm)
    masks = pmasks

    # Greedy cover: an upper bound.
    uncovered = full
    ub = 0
    while uncovered:
        best_gain = -1
        best = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best = m
        uncovered &= ~best
        ub += 1

    elem_subs = [[] for _ in range(u)]
    elem_sub_idx = [[] for _ in range(u)]
    for j, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            e = b.bit_length() - 1
            elem_subs[e].append(m)
            elem_sub_idx[e].append(j)
            mm ^= b
    conflict = []
    for subs in elem_subs:
        c = 0
        for m in subs:
            c |= m
        conflict.append(c)

    # Lower bounds: largest subset sizes summing to u, a packing of
    # elements no two of which share a subset, and fractional packing
    # weights (in eighths): round-robin increments keeping every
    # subset's total weight at most 1.
    total = 0
    lb = 0
    for s in sizes:
        total += s
        lb += 1
        if total >= u:
            break
    pool = full
    packing = 0
    while pool:
        b = pool & -pool
        packing += 1
        pool &= ~conflict[b.bit_length() - 1]
    if packing > lb:
        lb = packing
    loads = [0] * len(masks)
    weights = [0] * u
    changed = True
    while changed:
        changed = False
        for e in range(u):
            idxs = elem_sub_idx[e]
            if max(map(loads.__getitem__, idxs)) < 8:
                weights[e] += 1
                changed = True
                for j in idxs:
                    loads[j] += 1
    wsum0 = sum(weights)
    wlb = (wsum0 + 7) // 8
    if wlb > lb:
        lb = wlb
    if lb >= ub:
        return ub

    pref = [0]
    for s in sizes:
        pref.append(pref[-1] + s)
    memo = {}
    negconf = {1 << e: ~conflict[e] for e in range(u)}
    subs_by_bit = {1 << e: tuple(elem_subs[e]) for e in range(u)}

    # Decide coverability with k subsets for k = lb, lb+1, ..., ub-1,
    # branching on the subsets covering the lowest uncovered element.
    def dfs(uncovered, r, pop, wsum,
            pref=pref, memo=memo, negconf=negconf,
            subs_by_bit=subs_by_bit, weights=weights):
        if not uncovered:
            return True
        if pref[r] < pop or wsum > r * 8:
            return False
        prev = memo.get(uncovered)
        if prev is not None and prev >= r:
            return False
        # Packing bound on the uncovered elements.
        pool = uncovered
        cnt = 0
        while pool:
            cnt += 1
            if cnt > r:
                memo[uncovered] = r
                return False
            pool &= negconf[pool & -pool]
        subs = subs_by_bit[uncovered & -uncovered]
        if r == 1:
            for m in subs:
                if m & uncovered == uncovered:
                    return True
            memo[uncovered] = 1
            return False
        need = pop - pref[r - 1]
        wlimit = (r - 1) * 8
        for m in subs:
            gmask = m & uncovered
            g = gmask.bit_count()
            if g >= need:
                gw = 0
                mm = gmask
                while mm:
                    b = mm & -mm
                    gw += weights[b.bit_length() - 1]
                    mm ^= b
                if wsum - gw <= wlimit and dfs(uncovered & ~m, r - 1,
                                                pop - g, wsum - gw):
                    return True
        if prev is None or r > prev:
            memo[uncovered] = r
        return False

    for k in range(lb, ub):
        if dfs(full, k, u, wsum0):
            return k
    return ub


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = list(map(int, f.read().split()))
    pos = 1
    answers = []
    for _ in range(data[0]):
        u = data[pos]
        m_count = data[pos + 1]
        pos += 2
        masks = []
        for _ in range(m_count):
            k = data[pos]
            pos += 1
            mask = 0
            for j in range(pos, pos + k):
                mask |= 1 << data[j]
            pos += k
            masks.append(mask)
        answers.append(str(solve(u, masks)))
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Consanguinity audit (R12/R29): for every couple, the closest common ancestor within --max generations,
honouring SAME aliases. Test a link before applying it with hypothetical SAME edits.

    python3 -I tools/pribuznost.py [--osoby data/osoby.py] [--max 4]
        [--add '{"345": 77}'] [--remove '[201]']

Output per couple: child č., father x mother, (generations on the deeper side, on the shallower side, ancestor č.).
Compare the result with the dispensation degree written in the marriage entry (canon law counts the longer side).
"""
import argparse, json, runpy, sys
from functools import lru_cache


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--osoby', default='data/osoby.py')
    ap.add_argument('--max', type=int, default=4)
    ap.add_argument('--add', default='{}', help='JSON {alias: target} added to SAME')
    ap.add_argument('--remove', default='[]', help='JSON [alias, …] removed from SAME')
    a = ap.parse_args(argv)
    ns = runpy.run_path(a.osoby)
    P, SAME = ns['P'], dict(ns.get('SAME', {}))
    for k, v in json.loads(a.add).items():
        SAME[int(k)] = int(v)
    for k in json.loads(a.remove):
        SAME.pop(int(k), None)

    def canon(n):
        seen = set()
        while n in SAME and n not in seen:
            seen.add(n)
            n = SAME[n]
        return n

    def has(n):
        return n in P or n in SAME

    @lru_cache(None)
    def anc(n):
        n = canon(n)
        res = {n: 0}
        for p in (2 * n, 2 * n + 1):
            if has(p):
                for x, g in anc(p).items():
                    if x not in res or res[x] > g + 1:
                        res[x] = g + 1
        return res

    hits = 0
    for k in sorted(P):
        if k in SAME:
            continue
        f, m = 2 * k, 2 * k + 1
        if not (has(f) and has(m)):
            continue
        A, B = anc(f), anc(m)
        common = [(max(A[x], B[x]), min(A[x], B[x]), x) for x in set(A) & set(B)]
        if common:
            best = min(common)
            if best[0] <= a.max:
                hits += 1
                print(k, str(P[canon(f)].get('n', ''))[:24], 'x', str(P[canon(m)].get('n', ''))[:24], best)
    print(f'# {hits} couple(s) related within {a.max} generations', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())

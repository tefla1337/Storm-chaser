#!/usr/bin/env python3
"""Compare extraction passes file by file on the multiset of (unit, lo, hi). Usage: compare.py A.jsonl B.jsonl [-v]"""
import sys, json, collections
def load(p):
    d = collections.defaultdict(list)
    for line in open(p):
        line = line.strip()
        if not line: continue
        r = json.loads(line)
        if r.get('none'): d[r['file']]; continue
        d[r['file']].append(r)
    return d
def key(r):
    f = lambda x: None if x is None else round(float(x), 2)
    return (r.get('unit'), f(r.get('lo')), f(r.get('hi')))
a, b = load(sys.argv[1]), load(sys.argv[2]); verbose = '-v' in sys.argv
files = sorted(set(a) | set(b)); agree = 0
for f in files:
    ca, cb = collections.Counter(map(key, a.get(f, []))), collections.Counter(map(key, b.get(f, [])))
    only_a, only_b = ca - cb, cb - ca
    if not only_a and not only_b: agree += 1; continue
    print(f"{f[:2]}: A {sum(ca.values())} B {sum(cb.values())} | only A {sum(only_a.values())}, only B {sum(only_b.values())}")
    if verbose:
        for tag, only, src in (('A', only_a, a), ('B', only_b, b)):
            for k in only:
                q = next((r.get('quote', '') for r in src.get(f, []) if key(r) == k), '')
                print(f"     only {tag} {k}: {q[:110]}")
print(f"{agree} of {len(files)} files agree on every number; files seen: {len(files)}")

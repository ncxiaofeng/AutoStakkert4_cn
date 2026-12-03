# -*- coding: utf-8 -*-
import dfmlib, sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else 'thresh.'

for f, lab in [('dfm/TFORMMAIN.dfm', 'EN'), ('dfm_cn/TFORMMAIN.dfm', 'CN')]:
    root = dfmlib.parse(open(f, 'rb').read())
    nodes = list(root.walk())
    hit = None
    for n in nodes:
        c = n.get('Caption')
        if c and c.kind == 'str' and c.data == TARGET:
            hit = n
            break
    if hit is None:
        print(f'=== {lab}: no node with Caption {TARGET!r} ===')
        continue
    # find the enclosing groupbox
    parent = None
    for n in nodes:
        if hit in n.children:
            parent = n
            break
    print(f'=== {lab} : {TARGET!r} lives in {parent.cls} {parent.name} '
          f'({parent.get("Caption").data if parent.get("Caption") else ""}) ===')
    for c in ([parent] if parent else []) + (parent.children if parent else []):
        def g(p):
            v = c.get(p)
            return v.data if v is not None and v.kind in ('int', 'str') else None
        cap = g('Caption')
        print(f'   {c.cls:14s} {c.name:24s} L={g("Left"):>5} T={g("Top"):>5} '
              f'W={g("Width"):>5} H={g("Height"):>4} AutoSize={g("AutoSize")} Caption={cap!r}')
    print()

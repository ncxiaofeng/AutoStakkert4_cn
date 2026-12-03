# -*- coding: utf-8 -*-
"""Build the Chinese AutoStakkert.exe.

  1. patch runtime UTF-16 string literals in place (length-preserving)
  2. swap the 6 DFM form resources for their translated versions
  3. rebuild the PE resource section
"""
import struct, json, os, sys, glob, shutil
import patch
from code_translations import CT

SRC = os.environ.get("AS4_EN_EXE", "AutoStakkert_EN_original.exe.bak")
OUT = "AutoStakkert_cn.exe"

pe = patch.PE(SRC)
d = pe.data

# ---------------- 1. code string literals ----------------
lits = json.load(open('code_strings.json'))
bylit = {}
for r in lits:
    bylit.setdefault(r['text'], []).append(r)

patched = 0
skipped_long = []
missing = []
for en, cn in CT.items():
    occ = bylit.get(en)
    if not occ:
        missing.append(en)
        continue
    if len(cn) > len(en):
        skipped_long.append((en, len(en), cn, len(cn)))
        continue
    for r in occ:
        off = pe.rva2off(r['va'])
        n = struct.unpack_from('<I', d, off)[0]
        if n != r['chars']:
            continue
        cur = bytes(d[off+4:off+4+2*n]).decode('utf-16-le')
        if cur != en:
            continue
        end = off + 4 + 2*n
        if bytes(d[end:end+2]) != b'\0\0':
            continue                      # not the exact literal layout, skip
        b = cn.encode('utf-16-le')
        d[off+4:off+4+len(b)] = b
        d[off+4+len(b):end] = b'\0' * (2*n - len(b))   # zero the tail
        struct.pack_into('<I', d, off, len(cn))         # shorter length
        patched += 1

print(f"code literals patched : {patched}")
if skipped_long:
    print(f"SKIPPED (translation too long): {len(skipped_long)}")
    for en, le, cn, lc in skipped_long:
        print(f"   [{le}->{lc}] {en!r}")
if missing:
    print(f"not found in scan ({len(missing)}):")
    for m in missing:
        print(f"   {m!r}")

# ---------------- 2. translated DFM resources ----------------
transforms = {}
for f in sorted(glob.glob('dfm_cn/*.dfm')):
    name = os.path.basename(f)[:-4]
    blob = open(f, 'rb').read()
    transforms[(10, name)] = (lambda b: (lambda _old: b))(blob)

entries = pe.read_resources()
swapped = 0
for e in entries:
    if len(e['path']) == 3:
        key = (e['path'][0], e['path'][1])
        if key in transforms:
            new = transforms[key](e['data'])
            if new != e['data']:
                e['data'] = new
                swapped += 1
                print(f"  swapped {key[1]}: {len(e['data'])} bytes")
print(f"resources swapped     : {swapped}")

# ---------------- 3. rebuild PE ----------------
blob = pe.build_resource_blob(entries)
size = pe.write(OUT, blob, backup=False)
print(f"wrote {OUT}: {size} bytes")

# ---------------- 4. verify ----------------
pe2 = patch.PE(OUT)
newlits = {}
for f in sorted(glob.glob('dfm_cn/*.dfm')):
    pass
ok = 0
fail = []
for e in pe2.read_resources():
    if len(e['path']) == 3 and (e['path'][0], e['path'][1]) in transforms:
        want = transforms[(e['path'][0], e['path'][1])](None)
        if e['data'] == want:
            ok += 1
        else:
            fail.append(e['path'])
print(f"verify DFM resources  : {ok} ok, {len(fail)} bad {fail}")

import re
blob2 = open(OUT, 'rb').read()
bad = 0
for en, cn in CT.items():
    if len(cn) > len(en):
        continue
    if cn.encode('utf-16-le') not in blob2:
        print(f"  !! missing from output: {cn!r}")
        bad += 1
print(f"verify code literals   : {'all present' if bad == 0 else str(bad) + ' missing'}")

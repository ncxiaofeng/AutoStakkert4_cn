import patch, hashlib, sys, os

SRC = os.environ.get("AS4_EXE", "AutoStakkert.exe")
OUT = "rebuilt_noop.exe"

pe = patch.PE(SRC)
orig_entries = pe.read_resources()
print(f"original resources: {len(orig_entries)}")
print(f"res_rva=0x{pe.res_rva:x} res_size=0x{pe.res_size:x} file_alignment=0x{pe.file_align:x} sect_alignment=0x{pe.section_align:x}")

# no-op rebuild
blob = pe.build_resource_blob(orig_entries)
print(f"new blob size = {len(blob)}  (orig section rawsize = {pe.res_sec['rawsize']}, vsize = {pe.res_sec['vsize']})")
size = pe.write(OUT, blob)
print(f"wrote {OUT}: {size} bytes (orig {os.path.getsize(SRC)})")

# re-read the rebuilt exe and compare resource-by-resource
pe2 = patch.PE(OUT)
new_entries = pe2.read_resources()
print(f"\nrebuilt resources: {len(new_entries)}")

o = {(tuple(map(str, e['path'])), len(e['data']), hashlib.sha1(e['data']).hexdigest())
     for e in orig_entries}
n = {(tuple(map(str, e['path'])), len(e['data']), hashlib.sha1(e['data']).hexdigest())
     for e in new_entries}

missing = o - n
extra = n - o
print(f"identical resources: {len(o & n)}")
print(f"missing: {len(missing)}   extra: {len(extra)}")
for x in list(missing)[:10]:
    print("  MISSING", x[0], x[1])
for x in list(extra)[:10]:
    print("  EXTRA  ", x[0], x[1])

# also check tree order preserved
o_order = [tuple(map(str, e['path'])) for e in orig_entries]
n_order = [tuple(map(str, e['path'])) for e in new_entries]
print(f"\norder preserved: {o_order == n_order}")
if o_order != n_order:
    for a, b in zip(o_order, n_order):
        if a != b:
            print(f"  first order diff: {a} vs {b}")
            break

print("\nRESULT:", "PASS" if (not missing and not extra and o_order == n_order) else "FAIL")

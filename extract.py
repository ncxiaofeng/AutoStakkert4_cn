import struct, os, json

PATH = os.environ.get("AS4_EXE", "AutoStakkert.exe")
data = bytearray(open(PATH, 'rb').read())
pe_off = struct.unpack_from('<I', data, 0x3C)[0]
machine, nsec = struct.unpack_from('<HH', data, pe_off+4)
opt_size = struct.unpack_from('<H', data, pe_off+20)[0]
sec_off = pe_off + 24 + opt_size
secs = []
for i in range(nsec):
    o = sec_off + i*40
    nm = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', data, o+8)
    secs.append((nm, vaddr, vsize, rawptr, rawsize))

def rva2off(rva):
    for nm, va, vs, rp, rs in secs:
        if va <= rva < va + max(vs, rs):
            return rp + (rva - va)
    return None

dd_off = pe_off + 24 + (112 if machine == 0x8664 else 96)
RES_RVA, RES_SIZE = struct.unpack_from('<II', data, dd_off + 2*8)
RB = rva2off(RES_RVA)

entries = []
def rd_name(nid):
    o = RB + (nid & 0x7fffffff)
    ln = struct.unpack_from('<H', data, o)[0]
    return data[o+2:o+2+ln*2].decode('utf-16-le')

def walk(dir_off, path):
    base = RB + dir_off
    n_named, n_id = struct.unpack_from('<HH', data, base+12)
    for i in range(n_named + n_id):
        o = base + 16 + i*8
        nameid, offset = struct.unpack_from('<II', data, o)
        name = rd_name(nameid) if (nameid & 0x80000000) else nameid
        if offset & 0x80000000:
            walk(offset & 0x7fffffff, path + [name])
        else:
            d = RB + offset
            drva, dsize, cp, res = struct.unpack_from('<IIII', data, d)
            entries.append({'path': path + [name], 'drva': drva, 'size': dsize,
                            'dataoff': RB + (drva - RES_RVA), 'dirdataoff': d})

walk(0, [])

os.makedirs('dfm', exist_ok=True)
manifest = []
for e in entries:
    p = e['path']
    if len(p) == 3 and p[0] == 10 and isinstance(p[1], str) and p[1].startswith('TFORM'):
        blob = bytes(data[e['dataoff']:e['dataoff']+e['size']])
        fn = f"dfm/{p[1]}.dfm"
        open(fn, 'wb').write(blob)
        manifest.append({'name': p[1], 'file': fn, 'size': len(blob),
                         'dataoff': e['dataoff'], 'dirdataoff': e['dirdataoff'],
                         'drva': e['drva']})
        print(f"extracted {p[1]:16s} {len(blob):8d} bytes -> {fn}")

json.dump({'manifest': manifest, 'res_rva': RES_RVA, 'res_size': RES_SIZE,
           'entries': [{'path': [str(x) for x in e['path']], 'drva': e['drva'],
                        'size': e['size'], 'dataoff': e['dataoff'],
                        'dirdataoff': e['dirdataoff']} for e in entries]},
          open('res_manifest.json', 'w'), indent=1)
print("\nwrote res_manifest.json")

import os, struct, sys, collections, json

PATH = os.environ.get("AS4_EXE", "AutoStakkert.exe")
data = bytearray(open(PATH, 'rb').read())

pe_off = struct.unpack_from('<I', data, 0x3C)[0]
machine, nsec = struct.unpack_from('<HH', data, pe_off+4)
opt_size = struct.unpack_from('<H', data, pe_off+20)[0]
sec_off = pe_off + 24 + opt_size
secs = []
for i in range(nsec):
    o = sec_off + i*40
    name = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', data, o+8)
    secs.append(dict(name=name, vaddr=vaddr, vsize=vsize, rawptr=rawptr, rawsize=rawsize))

def rva2off(rva):
    for s in secs:
        if s['vaddr'] <= rva < s['vaddr'] + max(s['vsize'], s['rawsize']):
            return s['rawptr'] + (rva - s['vaddr'])
    return None

dd_off = pe_off + 24 + (112 if machine == 0x8664 else 96)
RES_RVA, RES_SIZE = struct.unpack_from('<II', data, dd_off + 2*8)
RB = rva2off(RES_RVA)   # resource blob file offset; all internal offsets are section-relative

print(f"resource rva=0x{RES_RVA:x} size=0x{RES_SIZE:x} fileoff=0x{RB:x}")

STD = {1:'CURSOR',2:'BITMAP',3:'ICON',4:'MENU',5:'DIALOG',6:'STRING',7:'FONTDIR',
       8:'FONT',9:'ACCELERATOR',10:'RCDATA',11:'MESSAGETABLE',12:'GROUP_CURSOR',
       14:'GROUP_ICON',16:'VERSION',17:'DLGINCLUDE',19:'PLUGPLAY',20:'VXD',
       21:'ANICURSOR',22:'ANIICON',23:'HTML',24:'MANIFEST'}

entries = []

def rd_name(nameid):
    o = RB + (nameid & 0x7fffffff)
    ln = struct.unpack_from('<H', data, o)[0]
    return data[o+2:o+2+ln*2].decode('utf-16-le')

def walk(dir_off, level, path):
    base = RB + dir_off
    n_named, n_id = struct.unpack_from('<HH', data, base+12)
    for i in range(n_named + n_id):
        o = base + 16 + i*8
        nameid, offset = struct.unpack_from('<II', data, o)
        name = rd_name(nameid) if (nameid & 0x80000000) else nameid
        if offset & 0x80000000:
            walk(offset & 0x7fffffff, level+1, path + [name])
        else:
            d = RB + offset
            drva, dsize, cp, res = struct.unpack_from('<IIII', data, d)
            entries.append(dict(path=path+[name], drva=drva, size=dsize,
                                dataoff=RB + (drva - RES_RVA)))

walk(0, 0, [])

print(f"total leaf resources: {len(entries)}\n")
bytype = collections.Counter()
for e in entries:
    t = e['path'][0]
    bytype[STD.get(t, str(t)) if isinstance(t, int) else t] += 1
print("=== resource types ===")
for k, v in bytype.most_common():
    print(f"  {k:16s} {v}")

def label(e):
    return "/".join(STD.get(p, str(p)) if isinstance(p, int) else p for p in e['path'])

print("\n=== all resources ===")
rows = sorted(entries, key=lambda e: (str(e['path'][0]), e['size']))
for e in rows:
    d = data[e['dataoff']:e['dataoff']+min(e['size'],8)]
    tag = 'DFM!' if d[:4] == b'TPF0' else ''
    print(f"  {label(e):52s} size={e['size']:8d} head={d.hex()[:16]} {tag}")

json.dump([dict(path=[str(p) for p in e['path']], drva=e['drva'], size=e['size'],
                dataoff=e['dataoff']) for e in entries],
          open('rsrc_index.json','w'), indent=1)
print("\nwrote rsrc_index.json")

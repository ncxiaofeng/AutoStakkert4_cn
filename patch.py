"""Rebuild a Delphi PE's .rsrc section with modified resources.

Requires .rsrc to be the LAST section (true for AutoStakkert!4) so that resizing
it needs no relocation of anything else.
"""
import struct, shutil, os

RES_DIR_ENTRY = 2          # IMAGE_DIRECTORY_ENTRY_RESOURCE


class PE:
    def __init__(self, path):
        self.path = path
        self.data = bytearray(open(path, 'rb').read())
        d = self.data
        self.pe = struct.unpack_from('<I', d, 0x3C)[0]
        self.machine, self.nsec = struct.unpack_from('<HH', d, self.pe + 4)
        self.opt_size = struct.unpack_from('<H', d, self.pe + 20)[0]
        self.is64 = self.machine == 0x8664
        self.dd_off = self.pe + 24 + (112 if self.is64 else 96)
        self.sec_off = self.pe + 24 + self.opt_size
        self.sections = []
        for i in range(self.nsec):
            o = self.sec_off + i * 40
            nm = bytes(d[o:o+8]).rstrip(b'\0').decode('latin1')
            vs, va, rs, rp = struct.unpack_from('<IIII', d, o + 8)
            self.sections.append(dict(idx=i, name=nm, vsize=vs, vaddr=va,
                                      rawsize=rs, rawptr=rp, hdr_off=o))
        self.section_align = struct.unpack_from('<I', d, self.pe + 24 + 32)[0]
        self.file_align = struct.unpack_from('<I', d, self.pe + 24 + 36)[0]
        self.res_rva, self.res_size = struct.unpack_from('<II', d, self.dd_off + RES_DIR_ENTRY * 8)
        self.res_sec = self.section_for_rva(self.res_rva)

    def section_for_rva(self, rva):
        for s in self.sections:
            if s['vaddr'] <= rva < s['vaddr'] + max(s['vsize'], s['rawsize']):
                return s
        raise KeyError(f"rva 0x{rva:x} not in any section")

    def rva2off(self, rva):
        s = self.section_for_rva(rva)
        return s['rawptr'] + (rva - s['vaddr'])

    # ---------- resource tree ----------
    def read_resources(self):
        """-> list of dicts {path:[type,name,lang], data: bytes, hdr:[..]} preserving order."""
        rb = self.rva2off(self.res_rva)
        d = self.data
        out = []

        def name_of(nid):
            o = rb + (nid & 0x7fffffff)
            ln = struct.unpack_from('<H', d, o)[0]
            return bytes(d[o+2:o+2+ln*2]).decode('utf-16-le')

        def walk(dir_off, path):
            base = rb + dir_off
            n_named, n_id = struct.unpack_from('<HH', d, base + 12)
            for i in range(n_named + n_id):
                o = base + 16 + i * 8
                nameid, offset = struct.unpack_from('<II', d, o)
                name = name_of(nameid) if (nameid & 0x80000000) else nameid
                if offset & 0x80000000:
                    walk(offset & 0x7fffffff, path + [name])
                else:
                    de = rb + offset
                    drva, dsize, cp, res = struct.unpack_from('<IIII', d, de)
                    blob = bytes(d[self.rva2off(drva): self.rva2off(drva) + dsize])
                    out.append(dict(path=path + [name], data=blob,
                                    named=[isinstance(p, str) for p in path + [name]],
                                    meta=(cp, res)))

        walk(0, [])
        return out

    def build_resource_blob(self, entries):
        """entries: list of {path, data, named, meta}. -> bytes of new .rsrc blob"""
        RES_RVA = self.res_rva
        dirs = []          # (header_bytes, [ (nameid_or_val, is_dir, target) ])
        # Build tree structure
        tree = {'children': {}, 'order': [], 'leaf': None, 'meta': None}
        for e in entries:
            cur = tree
            for i, p in enumerate(e['path']):
                key = p
                if key not in cur['children']:
                    cur['children'][key] = {'children': {}, 'order': [],
                                            'leaf': None, 'meta': None, 'key': key}
                    cur['order'].append(key)
                cur = cur['children'][key]
            cur['leaf'] = e['data']
            cur['meta'] = e.get('meta', (0, 0))

        # layout buffers
        dir_buf = bytearray()
        entry_buf = bytearray()
        data_buf = bytearray()
        name_buf = bytearray()
        name_cache = {}

        def add_name(s):
            if s in name_cache:
                return name_cache[s]
            off = len(name_buf)
            b = s.encode('utf-16-le')
            name_buf.extend(struct.pack('<H', len(s)) + b)
            if len(name_buf) % 4:
                name_buf.extend(b'\0' * (4 - len(name_buf) % 4))
            name_cache[s] = off
            return off

        # First pass: assign offsets by walking the tree in a fixed order.
        # Layout: [dir headers+entries interleaved per level, BFS] then names then data.
        # Simpler: reserve dir header space, then entries, recursively.
        nodes = []          # (node, parent_index) in allocation order

        def layout(node, is_root=False):
            idx = len(nodes)
            nodes.append(node)
            node['dir_index'] = idx
            for k in node['order']:
                layout(node['children'][k])
            return idx

        layout(tree, True)

        # Directory headers: root has 1 header. Then each internal node's children
        # live in ONE directory block (the node itself may be a leaf holder).
        # Standard layout: each directory block lists its children entries.
        # A node with children -> a directory; a node with a leaf -> a data entry.
        dir_headers = []    # (node, entries_offset_placeholder)
        for node in nodes:
            if node['order']:
                dir_headers.append(node)

        # standard layout: each directory header immediately followed by its entries
        cur = 0
        for node in dir_headers:
            node['hdr_off'] = cur
            node['ent_off'] = cur + 16
            cur += 16 + 8 * len(node['order'])
        dir_total = cur

        # names
        name_base = dir_total
        for node in dir_headers:
            for k in node['order']:
                if isinstance(k, str):
                    add_name(k)
        name_total = len(name_buf)
        # data entries: one per leaf-holding node, at level 3
        cur = name_base + name_total
        leaves = [n for n in nodes if n['leaf'] is not None]
        for n in leaves:
            n['de_off'] = cur
            cur += 16
        blob_hdr_end = cur

        # data blobs
        cur = (blob_hdr_end + 7) & ~7
        for n in leaves:
            n['data_off'] = cur
            cur += len(n['leaf'])
            cur = (cur + 7) & ~7

        buf = bytearray(cur)

        def put(off, b):
            buf[off:off+len(b)] = b

        # write dir headers + entries
        for node in dir_headers:
            toks = node['order']
            named = [t for t in toks if isinstance(t, str)]
            ids = [t for t in toks if not isinstance(t, str)]
            named_sorted = sorted(named)
            ids_sorted = sorted(ids)
            ordered = named_sorted + ids_sorted
            node['ordered'] = ordered
            hdr = struct.pack('<IIHHHH', 0, 0, 0, 0, len(named_sorted), len(ids_sorted))
            put(node['hdr_off'], hdr)
            for i, k in enumerate(ordered):
                child = node['children'][k]
                if isinstance(k, str):
                    nameid = 0x80000000 | (name_base + name_cache[k])
                else:
                    nameid = k
                if child['order']:
                    target = 0x80000000 | child['hdr_off']
                else:
                    target = child['de_off']
                put(node['ent_off'] + i * 8, struct.pack('<II', nameid, target))

        # write name strings
        put(name_base, bytes(name_buf))

        # write data entries + data
        for n in leaves:
            cp, res = n['meta']
            put(n['de_off'], struct.pack('<IIII', RES_RVA + n['data_off'],
                                         len(n['leaf']), cp, res))
            put(n['data_off'], n['leaf'])
        return bytes(buf)

    def write(self, out_path, new_res_blob, backup=False):
        if backup and not os.path.exists(self.path + '.bak'):
            shutil.copy2(self.path, self.path + '.bak')
        s = self.res_sec
        assert s['vaddr'] == self.res_rva, "resource RVA must equal section vaddr"
        # only safe if .rsrc is the last section by raw offset
        last = max(self.sections, key=lambda x: x['rawptr'] + x['rawsize'])
        assert last is s, f".rsrc is not the last section (last={last['name']})"

        d = bytearray(self.data[:s['rawptr']])      # keep everything before .rsrc
        d.extend(new_res_blob)
        pad = (-len(d)) % self.file_align
        d.extend(b'\0' * pad)

        # patch section header
        hdr = s['hdr_off']
        vsize = len(new_res_blob)
        struct.pack_into('<I', d, hdr + 8, vsize)                 # VirtualSize
        struct.pack_into('<I', d, hdr + 16, len(d) - s['rawptr'])  # SizeOfRawData
        # patch data directory entry
        struct.pack_into('<I', d, self.dd_off + RES_DIR_ENTRY * 8 + 4, vsize)
        # patch SizeOfImage
        size_of_image = (s['vaddr'] + vsize + self.section_align - 1) & ~(self.section_align - 1)
        struct.pack_into('<I', d, self.pe + 24 + 56, size_of_image)
        # zero the checksum (Windows only verifies it for drivers)
        struct.pack_into('<I', d, self.pe + 24 + 64, 0)

        open(out_path, 'wb').write(bytes(d))
        return len(d)


def make_exe(src, dst, transforms, backup=True):
    """transforms: dict{(type:int, name:str): callable(bytes)->bytes}"""
    pe = PE(src)
    entries = pe.read_resources()
    n = 0
    for e in entries:
        if len(e['path']) == 3:
            key = (e['path'][0], e['path'][1])
            if key in transforms:
                new = transforms[key](e['data'])
                if new != e['data']:
                    e['data'] = new
                    n += 1
    blob = pe.build_resource_blob(entries)
    size = pe.write(dst, blob, backup=False)
    return n, size, len(entries)

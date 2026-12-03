"""Minimal Delphi binary-DFM (TPF0) reader/writer with span tracking.

Value types (Classes.pas TValueType):
 0 vaNull  1 vaList  2 vaInt8  3 vaInt16  4 vaInt32  5 vaExtended
 6 vaString 7 vaIdent 8 vaFalse 9 vaTrue 10 vaBinary 11 vaSet
12 vaLString 13 vaNil 14 vaCollection 15 vaSingle 16 vaCurrency
17 vaDate 18 vaWString 19 vaInt64 20 vaUTF8String 21 vaDouble
"""
import struct, json

VA = dict(null=0, list=1, int8=2, int16=3, int32=4, extended=5, string=6,
          ident=7, false_=8, true_=9, binary=10, set_=11, lstring=12, nil=13,
          collection=14, single=15, currency=16, date=17, wstring=18, int64=19,
          utf8=20, double=21)


class Reader:
    def __init__(self, buf):
        self.b = buf
        self.p = 0

    def u8(self):
        v = self.b[self.p]; self.p += 1; return v

    def i32(self):
        v = struct.unpack_from('<i', self.b, self.p)[0]; self.p += 4; return v

    def i16(self):
        v = struct.unpack_from('<h', self.b, self.p)[0]; self.p += 2; return v

    def i64(self):
        v = struct.unpack_from('<q', self.b, self.p)[0]; self.p += 8; return v

    def rstr(self):
        """Read a length-prefixed string. Returns (text, vtype, span).
        span = (start_of_typetag, end) covering tag+len+payload."""
        start = self.p
        t = self.u8()
        if t == VA['string']:
            n = self.u8()
            s = self.b[self.p:self.p+n]; self.p += n
            return s.decode('latin1'), t, (start, self.p)
        if t == VA['lstring']:
            n = self.i32()
            s = self.b[self.p:self.p+n]; self.p += n
            return s.decode('latin1'), t, (start, self.p)
        if t == VA['utf8']:
            n = self.i32()
            s = self.b[self.p:self.p+n]; self.p += n
            return s.decode('utf-8'), t, (start, self.p)
        if t == VA['wstring']:
            n = self.i32()
            s = self.b[self.p:self.p+2*n].decode('utf-16-le'); self.p += 2*n
            return s, t, (start, self.p)
        raise ValueError(f"not a string vtype {t} at {start}")

    def value(self, ctx):
        """Returns (node_dict, spans_list). node = (kind, payload)."""
        start = self.p
        t = self.u8()
        spans = []
        if t == VA['null']:
            return ('null', None), spans
        if t == VA['list']:
            items = []
            while self.b[self.p] != VA['null']:
                v, sp = self.value(ctx); items.append(v); spans += sp
            self.p += 1
            return ('list', items), spans
        if t == VA['int8']:
            return ('int', self.u8()), spans
        if t == VA['int16']:
            return ('int', self.i16()), spans
        if t == VA['int32']:
            return ('int', self.i32()), spans
        if t == VA['int64']:
            return ('int', self.i64()), spans
        if t == VA['extended']:
            v = self.b[self.p:self.p+10]; self.p += 10
            return ('extended', bytes(v)), spans
        if t == VA['single']:
            v = struct.unpack_from('<f', self.b, self.p)[0]; self.p += 4
            return ('float', v), spans
        if t == VA['double']:
            v = struct.unpack_from('<d', self.b, self.p)[0]; self.p += 8
            return ('float', v), spans
        if t == VA['currency']:
            v = self.i64(); return ('int', v), spans
        if t == VA['date']:
            v = struct.unpack_from('<d', self.b, self.p)[0]; self.p += 8
            return ('float', v), spans
        if t == VA['string'] or t == VA['lstring'] or t == VA['utf8'] or t == VA['wstring']:
            self.p = start
            txt, _, (a, bb) = self.rstr()
            spans.append((a, bb, 'str', txt, dict(ctx)))
            return ('str', txt), spans
        if t == VA['ident']:
            self.p = start
            txt, _, (a, bb) = self.rstr()
            spans.append((a, bb, 'ident', txt, dict(ctx)))
            return ('ident', txt), spans
        if t == VA['false_']:
            return ('bool', False), spans
        if t == VA['true_']:
            return ('bool', True), spans
        if t == VA['nil']:
            return ('nil', None), spans
        if t == VA['binary']:
            n = self.i32()
            self.p += n
            return ('binary', n), spans
        if t == VA['set_']:
            items = []
            while self.b[self.p] != VA['null']:
                txt, _, (a, bb) = self.rstr()
                spans.append((a, bb, 'setitem', txt, dict(ctx)))
                items.append(txt)
            self.p += 1
            return ('set', items), spans
        if t == VA['collection']:
            n = self.i32()
            items = []
            for i in range(n):
                tt = self.u8()
                if tt != VA['list']:
                    raise ValueError(f"collection item tag {tt} at {self.p-1}")
                sub = dict(ctx); sub['%item'] = i
                props = []
                while self.b[self.p] != VA['null']:
                    pname, _, _ = self.rstr()
                    v, sp = self.value({**sub, 'prop': pname})
                    props.append((pname, v)); spans += sp
                self.p += 1
                items.append(props)
            if self.b[self.p] != VA['null']:
                raise ValueError(f"collection not terminated at {self.p}")
            self.p += 1
            return ('collection', items), spans
        raise ValueError(f"unknown vtype {t} at offset {start} ctx={ctx}")


def parse(buf):
    """Parse a TPF0 DFM. Returns (root_props, children, spans, endpos)."""
    assert buf[:4] == b'TPF0', "bad signature"
    r = Reader(buf)
    r.p = 4
    rootname, _, _ = r.rstr()
    prefix = r.u8()
    cls, _, _ = r.rstr()
    spans = []

    def read_props(ctx):
        props = []
        while r.b[r.p] != VA['null']:
            pname, pt, pspan = r.rstr()
            if pt == VA['wstring'] or pt == VA['utf8'] or pt == VA['lstring'] or pt == VA['string']:
                # property names are plain; record only if non-ascii-safe? skip
                pass
            v, sp = r.value({**ctx, 'prop': pname})
            props.append((pname, v))
            spans.extend(sp)
        r.p += 1
        return props

    rootprops = read_props({'obj': rootname, 'class': cls, 'path': rootname})
    children = []
    while True:
        nstart = r.p
        nm, _, _ = r.rstr()
        if nm == '' and r.b[r.p] == VA['int8'] and r.b[r.p+1] == 0:
            # trailing terminator: empty name, prefix 0
            pass
        if nm == '':
            # could be terminator or inherited-name marker
            pref = r.b[r.p]
            if pref in (0, 1) and r.p + 1 >= len(buf):
                break
            if pref == 0 and r.p + 1 >= len(buf):
                break
        if nm == '' and r.p >= len(buf) - 1:
            break
        children.append(nm)
        if len(children) > 10000:
            break

    return rootname, cls, rootprops, spans, r.p


def scan(buf):
    """Robust scan: parse root object with properties, then walk child objects the
    way TReader does, collecting string spans. Returns spans + final pos."""
    r = Reader(buf)
    r.p = 4
    rootname, _, _ = r.rstr()
    prefix = r.u8()
    cls, _, _ = r.rstr()
    spans = []
    tree = []

    def read_props(ctx):
        props = {}
        while r.b[r.p] != VA['null']:
            pname, _, pspan = r.rstr()
            v, sp = r.value({**ctx, 'prop': pname})
            props[pname] = v
            spans.extend(sp)
        r.p += 1
        return props

    def read_obj(ctx):
        name, _, _ = r.rstr()
        if name == '':
            return None
        prefix = r.u8()
        cls, _, _ = r.rstr()
        sub = {**ctx, 'obj': name, 'class': cls, 'path': ctx.get('path', '') + '.' + name}
        props = read_props(sub)
        node = {'name': name, 'prefix': prefix, 'class': cls, 'props': props, 'spans_from': len(spans)}
        # child objects: repeated until empty-name terminator
        kids = []
        while True:
            save = r.p
            nm, _, _ = r.rstr()
            if nm == '':
                r.p = save
                # consume terminator: ReadStr gives '' (1 byte vaString+len0 => 2 bytes)
                # then ReadPrefix byte
                nm2, _, _ = r.rstr()
                # after empty name, reader reads prefix and stops if 0
                if r.b[r.p] == 0:
                    r.p += 1
                    break
                else:
                    raise ValueError(f"unexpected after empty name at {r.p}")
            r.p = save
            k = read_obj(sub)
            if k is None:
                break
            kids.append(k)
        node['children'] = kids
        return node

    root = {'name': rootname, 'prefix': prefix, 'class': cls,
            'props': read_props({'obj': rootname, 'class': cls, 'path': rootname}),
            'children': []}
    while r.p < len(buf) - 4:
        save = r.p
        nm, _, _ = r.rstr()
        if nm == '':
            pref = r.b[r.p]; r.p += 1
            break
        r.p = save
        k = read_obj(root['path'])
        root['children'].append(k)
    return root, spans, r.p


if __name__ == '__main__':
    import os, sys
    data = open(sys.argv[1] if len(sys.argv) > 1 else
                os.environ.get("AS4_EXE", "AutoStakkert.exe"), 'rb').read()
    # locate TFORMMAIN resource
    import rsrcmod

"""Delphi binary DFM (TPF0) parser/serializer with byte-exact round-trip.

Empirical layout (validated on AutoStakkert!4's forms):
  root : 'TPF0'  ShortStr(Class) ShortStr(Name) props 0x00  children... 0x00
  child:         ShortStr(Name)  prefix:u8 ShortStr(Class) props 0x00  children... 0x00
  prop :  ShortStr(PropName) value
  value: vaNull(0) vaList(1) vaInt8(2) vaInt16(3) vaInt32(4) vaExtended(5)
         vaString(6) vaIdent(7) vaFalse(8) vaTrue(9) vaBinary(10) vaSet(11)
         vaLString(12) vaNil(13) vaCollection(14) vaSingle(15) vaCurrency(16)
         vaDate(17) vaWString(18) vaInt64(19) vaUTF8String(20) vaDouble(21)

ShortStr  = u8 length + that many bytes (latin1)
Str value = type tag + u32 charcount + payload   (or u8 len for vaString)
"""
import struct

VA_NULL, VA_LIST, VA_INT8, VA_INT16, VA_INT32, VA_EXT, VA_STRING, VA_IDENT, \
VA_FALSE, VA_TRUE, VA_BINARY, VA_SET, VA_LSTRING, VA_NIL, VA_COLLECTION, \
VA_SINGLE, VA_CURRENCY, VA_DATE, VA_WSTRING, VA_INT64, VA_UTF8, VA_DOUBLE = range(22)

STRTAGS = (VA_STRING, VA_LSTRING, VA_WSTRING, VA_UTF8)


class DFMError(Exception):
    pass


class Node:
    __slots__ = ('name', 'cls', 'prefix', 'props', 'children', 'path', 'root')

    def __init__(self, name, cls, prefix=0, path='', root=False):
        self.name, self.cls, self.prefix = name, cls, prefix
        self.props = []          # list[(propname, Value)]
        self.children = []
        self.path = path
        self.root = root

    def get(self, pname):
        for k, v in self.props:
            if k == pname:
                return v
        return None

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


class Value:
    """kind: 'null','list','int','float','ext','str','ident','bool','nil',
             'binary','set','collection'"""
    __slots__ = ('kind', 'data', 'span', 'vtype')

    def __init__(self, kind, data, vtype=None):
        self.kind, self.data, self.vtype = kind, data, vtype
        self.span = None      # (start,end) in source for STRING-typed values


class Parser:
    def __init__(self, buf):
        self.b = buf
        self.p = 0

    def u8(self):
        v = self.b[self.p]; self.p += 1; return v

    def i32(self):
        v = struct.unpack_from('<i', self.b, self.p)[0]; self.p += 4; return v

    def shortstr(self):
        n = self.u8()
        s = self.b[self.p:self.p+n]; self.p += n
        return s.decode('latin1')

    def value(self, ctx):
        start = self.p
        t = self.u8()
        if t == VA_NULL:
            return Value('null', None)
        if t == VA_LIST:
            items = []
            while self.b[self.p] != VA_NULL:
                items.append(self.value(ctx))
            self.p += 1
            return Value('list', items)
        if t == VA_INT8:
            v = self.u8()
            return Value('int', v - 256 if v > 127 else v, VA_INT8)
        if t == VA_INT16:
            v = struct.unpack_from('<h', self.b, self.p)[0]; self.p += 2
            return Value('int', v, VA_INT16)
        if t == VA_INT32:
            return Value('int', self.i32(), VA_INT32)
        if t == VA_INT64:
            v = struct.unpack_from('<q', self.b, self.p)[0]; self.p += 8
            return Value('int', v, VA_INT64)
        if t == VA_EXT:
            v = self.b[self.p:self.p+10]; self.p += 10; return Value('ext', bytes(v))
        if t == VA_SINGLE:
            v = struct.unpack_from('<f', self.b, self.p)[0]; self.p += 4
            return Value('float', v, VA_SINGLE)
        if t == VA_DOUBLE:
            v = struct.unpack_from('<d', self.b, self.p)[0]; self.p += 8
            return Value('float', v, VA_DOUBLE)
        if t == VA_CURRENCY:
            return Value('int', self.i64(), VA_INT64)
        if t == VA_DATE:
            v = struct.unpack_from('<d', self.b, self.p)[0]; self.p += 8
            return Value('float', v, VA_DATE)
        if t in STRTAGS:
            self.p = start
            vs = self.value_str()
            return vs
        if t == VA_IDENT:
            self.p = start
            return self.value_str(kind='ident')
        if t == VA_FALSE:
            return Value('bool', False)
        if t == VA_TRUE:
            return Value('bool', True)
        if t == VA_NIL:
            return Value('nil', None)
        if t == VA_BINARY:
            n = self.i32()
            v = self.b[self.p:self.p+n]; self.p += n
            return Value('binary', bytes(v))
        if t == VA_SET:
            # set members are bare ShortStrings (no value tag), then vaNull
            items = []
            while self.b[self.p] != VA_NULL:
                items.append(self.shortstr())
            self.p += 1
            return Value('set', items)
        if t == VA_COLLECTION:
            # no count field: a run of vaList..vaNull items, ended by vaNull
            items = []
            while self.b[self.p] != VA_NULL:
                tt = self.u8()
                if tt != VA_LIST:
                    raise DFMError(f"collection item tag {tt} at {self.p-1} ctx={ctx}")
                props = []
                while self.b[self.p] != VA_NULL:
                    pn = self.shortstr()
                    props.append((pn, self.value({**ctx, 'prop': pn})))
                self.p += 1
                items.append(props)
            self.p += 1
            return Value('collection', items)
        raise DFMError(f"unknown vtype {t} at {start} ctx={ctx}")

    def value_str(self, kind='str'):
        start = self.p
        t = self.u8()
        if t == VA_STRING:
            n = self.u8()
            s = self.b[self.p:self.p+n].decode('latin1'); self.p += n
        elif t == VA_LSTRING:
            n = self.i32()
            s = self.b[self.p:self.p+n].decode('latin1'); self.p += n
        elif t == VA_UTF8:
            n = self.i32()
            s = self.b[self.p:self.p+n].decode('utf-8'); self.p += n
        elif t == VA_WSTRING:
            n = self.i32()
            s = self.b[self.p:self.p+2*n].decode('utf-16-le'); self.p += 2*n
        elif t == VA_IDENT:
            n = self.u8()
            s = self.b[self.p:self.p+n].decode('latin1'); self.p += n
        else:
            raise DFMError(f"not a string tag {t} at {start}")
        v = Value(kind, s, t)
        v.span = (start, self.p)
        return v

    def props(self, ctx):
        out = []
        while self.b[self.p] != VA_NULL:
            pn = self.shortstr()
            out.append((pn, self.value({**ctx, 'prop': pn})))
        self.p += 1
        return out

    def read_node(self, ctx, root=False, path=''):
        # Both root and child components store: ShortStr(ClassName), ShortStr(Name).
        # (verified byte-for-byte; there is no leading flags byte)
        cls = self.shortstr()
        name = self.shortstr()
        if not root and cls == '' and name == '':
            return None
        mypath = (path + '.' + name) if path else name
        n = Node(name, cls, 0, mypath, root=root)
        n.props = self.props({'obj': name, 'class': cls, 'path': mypath})
        # children end with a single 0x00 terminator byte
        while self.p < len(self.b) and self.b[self.p] != VA_NULL:
            kid = self.read_node(ctx, path=mypath)
            if kid is None:
                break
            n.children.append(kid)
        if self.p < len(self.b):
            self.p += 1
        return n

    def parse(self):
        if self.b[:4] != b'TPF0':
            raise DFMError("bad signature")
        self.p = 4
        root = self.read_node({}, root=True)
        if self.p != len(self.b):
            raise DFMError(f"trailing bytes: parsed {self.p} of {len(self.b)}")
        return root


# ---------- serializer ----------

def _w_shortstr(out, s):
    b = s.encode('latin1')
    if len(b) > 255:
        raise DFMError("shortstr too long")
    out.append(bytes([len(b)]) + b)


def _w_strval(out, kind, vtype, s):
    if vtype == VA_STRING:
        b = s.encode('latin1')
        if len(b) > 255:
            # promote to vaLString
            out.append(bytes([VA_LSTRING]) + struct.pack('<i', len(b)) + b)
            return
        out.append(bytes([VA_STRING, len(b)]) + b)
    elif vtype == VA_LSTRING:
        b = s.encode('latin1')
        out.append(bytes([VA_LSTRING]) + struct.pack('<i', len(b)) + b)
    elif vtype == VA_UTF8:
        b = s.encode('utf-8')
        out.append(bytes([VA_UTF8]) + struct.pack('<i', len(b)) + b)
    elif vtype == VA_WSTRING:
        b = s.encode('utf-16-le')
        out.append(bytes([VA_WSTRING]) + struct.pack('<i', len(s)) + b)
    elif vtype == VA_IDENT:
        b = s.encode('latin1')
        out.append(bytes([VA_IDENT, len(b)]) + b)
    else:
        raise DFMError(f"bad str vtype {vtype}")


def write_value(out, v):
    k = v.kind
    if k == 'null':
        out.append(bytes([VA_NULL]))
    elif k == 'list':
        out.append(bytes([VA_LIST]))
        for i in v.data:
            write_value(out, i)
        out.append(bytes([VA_NULL]))
    elif k == 'int':
        d = v.data
        if -128 <= d <= 127 and v.vtype == VA_INT8:
            out.append(bytes([VA_INT8, d & 0xFF]))
        elif -32768 <= d <= 32767 and v.vtype == VA_INT16:
            out.append(bytes([VA_INT16]) + struct.pack('<h', d))
        elif -(2**31) <= d < 2**31 and v.vtype == VA_INT32:
            out.append(bytes([VA_INT32]) + struct.pack('<i', d))
        elif v.vtype == VA_INT64:
            out.append(bytes([VA_INT64]) + struct.pack('<q', d))
        else:
            raise DFMError(f"int vtype {v.vtype} value {d}")
    elif k == 'float':
        if v.vtype == VA_DOUBLE:
            out.append(bytes([VA_DOUBLE]) + struct.pack('<d', v.data))
        elif v.vtype == VA_SINGLE:
            out.append(bytes([VA_SINGLE]) + struct.pack('<f', v.data))
        elif v.vtype == VA_DATE:
            out.append(bytes([VA_DATE]) + struct.pack('<d', v.data))
        else:
            raise DFMError(f"float vtype {v.vtype}")
    elif k == 'ext':
        out.append(bytes([VA_EXT]) + v.data)
    elif k == 'str':
        _w_strval(out, 'str', v.vtype, v.data)
    elif k == 'ident':
        _w_strval(out, 'ident', VA_IDENT, v.data)
    elif k == 'bool':
        out.append(bytes([VA_TRUE if v.data else VA_FALSE]))
    elif k == 'nil':
        out.append(bytes([VA_NIL]))
    elif k == 'binary':
        out.append(bytes([VA_BINARY]) + struct.pack('<i', len(v.data)) + v.data)
    elif k == 'set':
        out.append(bytes([VA_SET]))
        for i in v.data:
            _w_shortstr(out, i)
        out.append(bytes([VA_NULL]))
    elif k == 'collection':
        out.append(bytes([VA_COLLECTION]))
        for item in v.data:
            out.append(bytes([VA_LIST]))
            for pn, pv in item:
                _w_shortstr(out, pn)
                write_value(out, pv)
            out.append(bytes([VA_NULL]))
        out.append(bytes([VA_NULL]))
    else:
        raise DFMError(f"bad kind {k}")


def write_node(out, n):
    if n.root:
        out.append(b'TPF0')
    _w_shortstr(out, n.cls)
    _w_shortstr(out, n.name)
    for pn, pv in n.props:
        _w_shortstr(out, pn)
        write_value(out, pv)
    out.append(bytes([VA_NULL]))
    for c in n.children:
        write_node(out, c)
    out.append(bytes([VA_NULL]))


def serialize(root):
    out = []
    write_node(out, root)
    return b''.join(out)


def parse(buf):
    return Parser(buf).parse()


def roundtrip(path):
    buf = open(path, 'rb').read()
    root = parse(buf)
    out = serialize(root)
    ok = out == buf
    print(f"{path}: in={len(buf)} out={len(out)} {'OK' if ok else 'MISMATCH'}")
    if not ok:
        n = min(len(buf), len(out))
        for i in range(n):
            if buf[i] != out[i]:
                print(f"  first diff at 0x{i:x}: in={buf[i-3:i+8].hex()} out={out[i-3:i+8].hex()}")
                break
        else:
            print(f"  length differs only; extra in={buf[n:n+16].hex()} out={out[n:n+16].hex()}")
    return ok


if __name__ == '__main__':
    import glob
    allok = True
    for f in sorted(glob.glob('dfm/*.dfm')):
        allok &= roundtrip(f)
    print("\nROUND-TRIP:", "ALL OK" if allok else "FAILURES PRESENT")

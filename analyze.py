import os, struct, re, sys, collections

path = os.environ.get("AS4_EXE", "AutoStakkert.exe")
data = open(path, 'rb').read()
print(f"file size: {len(data):,} bytes")

# --- PE header ---
pe_off = struct.unpack_from('<I', data, 0x3C)[0]
assert data[pe_off:pe_off+4] == b'PE\0\0', "not PE"
machine, nsec = struct.unpack_from('<HH', data, pe_off+4)
ts = struct.unpack_from('<I', data, pe_off+8)[0]
import datetime
print(f"machine: 0x{machine:04x} ({'x64' if machine==0x8664 else 'x86'})  sections: {nsec}")
print(f"timestamp: {datetime.datetime.utcfromtimestamp(ts)}")

opt_size = struct.unpack_from('<H', data, pe_off+20)[0]
sec_off = pe_off + 24 + opt_size
secs = []
for i in range(nsec):
    o = sec_off + i*40
    name = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, vaddr, rawsize, rawptr = struct.unpack_from('<IIII', data, o+8)
    secs.append((name, vaddr, vsize, rawptr, rawsize))
    print(f"  {name:8s} vaddr=0x{vaddr:08x} vsize=0x{vsize:08x} raw=0x{rawptr:08x} rawsize=0x{rawsize:08x}")

def rva2off(rva):
    for name, vaddr, vsize, rawptr, rawsize in secs:
        if vaddr <= rva < vaddr + max(vsize, rawsize):
            return rawptr + (rva - vaddr)
    return None

# --- imports ---
# data directory at opt header offset 112 for PE32+
dd_off = pe_off + 24 + (112 if machine == 0x8664 else 96)
def dd(idx):
    rva, size = struct.unpack_from('<II', data, dd_off + idx*8)
    return rva, size

def read_cstr(off):
    e = data.index(b'\0', off)
    return data[off:e].decode('latin1')

imp_rva, imp_size = dd(1)
print("\n=== imported DLLs ===")
if imp_rva:
    o = rva2off(imp_rva)
    while True:
        ilt, tstamp, fwd, name_rva, iat = struct.unpack_from('<IIIII', data, o)
        if name_rva == 0: break
        dll = read_cstr(rva2off(name_rva))
        print("  ", dll)
        o += 20

# --- resources ---
res_rva, res_size = dd(2)
print(f"\n=== resources === rva=0x{res_rva:x} size=0x{res_size:x}")

# --- language / compiler fingerprint ---
print("\n=== fingerprint ===")
markers = {
    'Delphi/Embarcadero stub': b'This program must be run under Win64',
    'DELPHI RTTI (TForm)': b'TForm',
    'Delphi SysUtils': b'SysUtils',
    'Borland': b'Borland',
    'Embarcadero': b'Embarcadero',
    'Go runtime': b'Go build ID',
    'Go runtime2': b'runtime.main',
    'MSVC': b'Microsoft Visual C++',
    'Qt': b'Qt6Core',
    'VCL Forms': b'TApplication',
    'VCL Controls': b'TControl',
    'Delphi VCL unit': b'Vcl.Forms',
    'FFmpeg': b'ffmpeg',
    'libav': b'libavcodec',
}
for k, v in markers.items():
    n = data.count(v)
    if n: print(f"  {k}: {n} hits")

# --- ASCII strings sample: look for UI text ---
def ascii_strings(b, minlen=6):
    return re.findall(rb'[\x20-\x7e]{%d,}' % minlen, b)

# Look in the rdata / data sections for readable text
allstr = ascii_strings(data, 8)
print(f"\ntotal ascii strings >=8: {len(allstr):,}")

# sample strings that look like UI labels
interesting = [s.decode('latin1') for s in allstr if re.match(rb'^[A-Z][a-zA-Z0-9 /&%\-\.]{5,60}$', s)]
print(f"UI-ish strings: {len(interesting):,}")
for s in interesting[:60]:
    print("   ", s)

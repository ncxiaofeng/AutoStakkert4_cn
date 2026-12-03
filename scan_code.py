"""Scan the PE for UTF-16 string literals in code sections (Delphi `string` is UTF-16)."""
import os, struct, re, sys, collections, json

PATH = os.environ.get("AS4_EN_EXE", "AutoStakkert_EN_original.exe.bak")
data = open(PATH, 'rb').read()
pe = struct.unpack_from('<I', data, 0x3C)[0]
nsec = struct.unpack_from('<H', data, pe+6)[0]
opt = struct.unpack_from('<H', data, pe+20)[0]
so = pe + 24 + opt
secs = []
for i in range(nsec):
    o = so + i*40
    nm = data[o:o+8].rstrip(b'\0').decode('latin1')
    vs, va, rs, rp = struct.unpack_from('<IIII', data, o+8)
    secs.append((nm, va, vs, rp, rs))

# UTF-16LE runs of printable ASCII, terminated by 0000
def scan_utf16(blob, base_va, secname):
    out = []
    i = 0
    n = len(blob) - 2
    while i < n:
        c = blob[i]
        if 32 <= c < 127 and blob[i+1] == 0:
            j = i
            s = []
            while j < n and blob[j+1] == 0 and 32 <= blob[j] < 127:
                s.append(chr(blob[j])); j += 2
            if len(s) >= 5:
                out.append((base_va + i, ''.join(s)))
            i = j
        else:
            i += 1
    return out

# full-string blob detection: Delphi puts literals in .data/.text contiguously.
# Look for the pattern: u32 charcount ; u16 chars ; 0000
# printable ASCII plus tab/CR/LF: Delphi literals routinely embed CRLF for
# multi-line captions, so they must be part of a valid run.
_CH = rb'[\x09\x0a\x0d\x20-\x7e]'


def scan_delphi_lit(blob, base_va, secname):
    out = []
    for m in re.finditer(rb'(?:(?:' + _CH + rb'\x00){4,})\x00\x00', blob):
        s = m.group()[:-2].decode('utf-16-le')
        pre = m.start() - 4
        if pre >= 0:
            cnt = struct.unpack_from('<I', blob, pre)[0]
            if cnt == len(s):
                out.append((base_va + pre, s, cnt))
    return out

alls = []
for nm, va, vs, rp, rs in secs:
    if nm in ('.text', '.data', '.rdata', '.didata'):
        blob = data[rp:rp+rs]
        for addr, s, cnt in scan_delphi_lit(blob, va, nm):
            alls.append(dict(sec=nm, va=addr, text=s, chars=cnt))

print(f"Delphi UTF-16 literals (count-prefixed): {len(alls)}")

def looks_ui(s):
    if not any(c.isalpha() for c in s):
        return False
    if re.match(r'^[A-Za-z0-9_./\\:\- ]+$', s) and len(s) < 12:
        return False
    # must contain a space or punctuation typical of a sentence
    return (' ' in s) or (len(s) > 18)

ui = [r for r in alls if looks_ui(r['text'])]
print(f"looks like UI/sentence text: {len(ui)}")
uniq = {}
for r in ui:
    uniq.setdefault(r['text'], []).append(r)
print(f"unique: {len(uniq)}")

json.dump(alls, open('code_strings.json', 'w'), indent=1, ensure_ascii=False)

print("\n=== samples ===")
for s in sorted(uniq, key=len, reverse=True)[:60]:
    print(f"  {len(s):4d} {s!r}")

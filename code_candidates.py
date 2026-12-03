# -*- coding: utf-8 -*-
"""Pick out genuine user-facing messages from the Delphi UTF-16 literals."""
import json, re, collections

alls = json.load(open('code_strings.json'))
uniq = collections.OrderedDict()
for r in alls:
    uniq.setdefault(r['text'], []).append(r)

JUNK = [
    re.compile(r'^[A-Za-z]:\\'),
    re.compile(r'^(HKEY|SOFTWARE|SYSTEM|Control|Software|\\SYSTEM)\\', re.I),
    re.compile(r'\.pas\b'),
    re.compile(r'^[A-Z][A-Z0-9_]{7,}$'),
    re.compile(r'^_[a-z_]+$'),
    re.compile(r'^[\w\|\\/\.\*;\-]+$'),            # single token / mask / path-ish
    re.compile(r'^[A-Za-z0-9_]+$'),
    re.compile(r'[%]'),                            # format strings
    re.compile(r'^(?:d{2,4}|y{2,4}|h{2}|n{2}|s{2})[\s\-:.,]'),   # date fmt
    re.compile(r'^[\d\s\.\,\-_/:]+$'),
    re.compile(r'^ABCDEF|^0123456789'),
    re.compile(r'^T[A-Z]\w+$|^Form\w+$|^Img\w+$|^Jv\w+$|^TJv\w+$|^TG?\w*\d+$'),
    re.compile(r'^\w+=[\w\.]+'),
]
BORING = {
    'mp4 mkv mov avi', 'They are... among us.', 'It is not all ok!',
    'dddd, dd MMMMM yyyy HH:nn:ss', 'yyyy-mm-dd hh:nn:ss.zzz', 'yyyy-mm-dd hh:nn',
    '[automatic]-vcodec rawvideo -an -pix_fmt bgr24',
    '[bn] [ff] [li] [ei] AS_[sc] [qe] [ac] [ri] [rs]',
    '[bn] [ff] [li] [ei] [qe] [ac] [ri] [rs]',
    '(method code=%p, data=%p)',
}

def is_candidate(s):
    t = s.strip()
    if len(t) < 8 or len(t) > 200:
        return False
    words = re.findall(r"[A-Za-z']+", t)
    if len(words) < 3:
        return False
    if re.search(r'\bPas\b|\.pas\b', t):
        return False
    for j in JUNK:
        if j.search(t):
            return False
    if t in BORING:
        return False
    # reject clear code identifiers / component names dumped in lists
    if len(words) >= 3 and not re.search(r'[a-z]{3}', t):
        return False
    return True

cands = [s for s in uniq if is_candidate(s)]
print(f"candidates: {len(cands)} / {len(uniq)} unique literals")
json.dump(cands, open('code_todo.json', 'w'), indent=1, ensure_ascii=False)

for i, s in enumerate(sorted(cands, key=lambda x: x.strip().lower())):
    print(f"{i:4d} [{len(s):3d}] {s!r}")

# -*- coding: utf-8 -*-
import json, re, collections
from code_translations import CT

alls = json.load(open('code_strings.json'))
uniq = collections.OrderedDict()
for r in alls:
    uniq.setdefault(r['text'], []).append(r)

RTTI = re.compile(r'TypeInfo|GetHashCode|HKEY_|Array|property |function |procedure |'
                  r'constructor |destructor |operator |class |const |dynamic |'
                  r' of object|index |Dispatch|OleStr|Cardinal|ShortInt|Boolean')
BAD = re.compile(r'\.pas|\.exe|\.dll|https?://|%[sdu]|\\|/|\||\*|\{|\}|\[|\]|<|>')

out = []
for s in uniq:
    t = s.strip()
    if s in CT or len(t) < 6 or len(t) > 90:
        continue
    words = re.findall(r"[A-Za-z']+", t)
    if len(words) < 2:
        continue
    if RTTI.search(t) or BAD.search(t):
        continue
    out.append(s)

print(f'untranslated multi-word literals: {len(out)}')
for s in sorted(out, key=lambda x: x.lower()):
    print(f'  [{len(s):3d}] {s!r}')

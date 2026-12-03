import glob, json, dfmlib, collections, re

TEXT_PROPS = {'Caption', 'Text', 'Hint', 'Title', 'Lines.Strings', 'Filter'}
# never translate: identifiers / file masks / templates / defaults
NO_TRANSLATE_RE = re.compile(
    r'^(?:'
    r'[A-Za-z]:\\|\\\\|https?://|www\.|[\w.\-]+\.(?:exe|dll|ini|txt|as3)$'
    r'|[\*\.\w;: ]*\*\.\w+.*'          # file masks
    r'|\s*[\[\(].*?\]\s*(?:\[.*?\]\s*)*$'  # '[...]' format templates
    r')', re.I)

rows = []
for f in sorted(glob.glob('dfm/*.dfm')):
    form = f.split('/')[-1][:-4]
    root = dfmlib.parse(open(f, 'rb').read())
    for node in root.walk():
        for pn, pv in node.props:
            stack = [pv]
            while stack:
                v = stack.pop()
                if v.kind == 'str':
                    if pn in TEXT_PROPS and v.data.strip():
                        rows.append(dict(form=form, cls=node.cls, obj=node.name,
                                         prop=pn, text=v.data))
                elif v.kind == 'list':
                    stack.extend(v.data)

uniq = collections.OrderedDict()
for r in rows:
    uniq.setdefault(r['text'], []).append(r)

print(f"occurrences={len(rows)}  unique={len(uniq)}")
json.dump(list(uniq.keys()), open('todo_texts.json', 'w'), indent=1, ensure_ascii=False)

# emit a compact review listing
with open('todo_review.txt', 'w', encoding='utf-8') as fh:
    cur = None
    for t, rs in uniq.items():
        form = rs[0]['form'].replace('dfm\\TFORM', '')
        print(f"[{form:11s}|{rs[0]['cls']:12s}|{rs[0]['prop']:13s}] {t!r}", file=fh)
print("wrote todo_review.txt")

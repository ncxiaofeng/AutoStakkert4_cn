import glob, json, collections, dfmlib

# properties that hold user-visible text
TEXT_PROPS = {
    'Caption', 'Text', 'Hint', 'Title', 'Version', 'Description', 'Comments',
    'Filter', 'InitialDir', 'FileName', 'TabCaption', 'ToolTip', 'Header',
}
# properties whose string values are NEVER UI text (identifiers, class/file names)
SKIP_PROPS = {
    'Name', 'Font.Name', 'Font.Charset', 'StyleName', 'ClassName',
    'OnClick', 'OnChange', 'OnCreate', 'OnClose', 'OnShow', 'OnTimer',
    'OnMouseDown', 'OnMouseUp', 'OnMouseMove', 'OnKeyDown', 'OnKeyUp',
    'OnKeyPress', 'OnDblClick', 'OnEnter', 'OnExit', 'OnResize',
    'OnPaint', 'OnDestroy', 'OnActivate', 'OnDeactivate', 'OnHide',
    'OnDropFiles', 'OnDragDrop', 'OnDragOver', 'OnStartDrag', 'OnEndDrag',
    'OnMouseWheel', 'OnMouseWheelDown', 'OnMouseWheelUp', 'OnContextPopup',
    'OnCanResize', 'OnConstrainedResize', 'OnGesture', 'OnShortCut',
    'OnCloseQuery', 'OnException', 'OnIdle', 'OnShortCut',
    'ExplicitLeft', 'ExplicitTop', 'ExplicitWidth', 'ExplicitHeight',
    'HelpKeyword', 'HelpContext', 'ImageName', 'Images', 'Glyph.Data',
    'Picture.Data', 'Icon.Data', 'PopupMenu', 'Data',
}

report = collections.defaultdict(list)
allrows = []

for f in sorted(glob.glob('dfm/*.dfm')):
    form = f.split('/')[-1][:-4]
    root = dfmlib.parse(open(f, 'rb').read())

    def walk_val(v, node, prop, subpath=''):
        if v.kind == 'str':
            if prop in SKIP_PROPS:
                return
            allrows.append(dict(form=form, obj=node.name, cls=node.cls,
                                path=subpath or node.path, prop=prop,
                                text=v.data, vtype=v.vtype))
        elif v.kind == 'list':
            for i, it in enumerate(v.data):
                walk_val(it, node, prop, (subpath or node.path) + f'[{i}]')
        elif v.kind == 'collection':
            for i, item in enumerate(v.data):
                for pn, pv in item:
                    walk_val(pv, node, pn, (subpath or node.path) + f'.item{i}')
        elif v.kind == 'set':
            pass

    for node in root.walk():
        for pn, pv in node.props:
            walk_val(pv, node, pn)

# filter out empties and pure punctuation
rows = [r for r in allrows if r['text'].strip() and any(c.isalpha() for c in r['text'])]
print(f"total str values: {len(allrows)}   with letters: {len(rows)}")

byprop = collections.Counter(r['prop'] for r in rows)
print("\n=== by property ===")
for k, v in byprop.most_common(30):
    print(f"  {k:28s} {v}")

byform = collections.Counter(r['form'] for r in rows)
print("\n=== by form ===")
for k, v in byform.most_common():
    print(f"  {k:20s} {v}")

# unique texts
uniq = {}
for r in rows:
    uniq.setdefault(r['text'], []).append(r)
print(f"\nunique texts: {len(uniq)}")

json.dump(rows, open('strings_raw.json', 'w'), indent=1, ensure_ascii=False)

print("\n=== sample Caption/Text strings ===")
n = 0
for r in rows:
    if r['prop'] in ('Caption', 'Text', 'Hint') and r['text'].strip():
        print(f"  [{r['form']}::{r['cls']}] {r['path']}.{r['prop']} = {r['text']!r}")
        n += 1
        if n > 70:
            break

# -*- coding: utf-8 -*-
"""Apply the Chinese translation table to the extracted DFMs and write them back."""
import glob, os, sys, json
import dfmlib
from dfmlib import VA_WSTRING, VA_UTF8
from translations import T, ALTAZ_MEMO

TEXT_PROPS = {'Caption', 'Text', 'Hint', 'Title', 'Lines.Strings', 'Filter'}

# control types whose .Text is real data (filenames / values), never translate
DATA_TEXT_CLASSES = {'TEdit', 'TJvEdit', 'TMaskEdit', 'TComboBox', 'TJvComboBox',
                     'TSpinEdit', 'TJvSpinEdit', 'TListBox', 'TStringGrid'}


def needs_unicode(s):
    return any(ord(c) > 127 for c in s)


def set_str(v, newtext):
    v.data = newtext
    if needs_unicode(newtext):
        if v.vtype != VA_WSTRING:
            v.vtype = VA_WSTRING
    elif v.vtype == VA_WSTRING:
        v.vtype = VA_UTF8


def apply(path, stats):
    buf = open(path, 'rb').read()
    root = dfmlib.parse(buf)
    form = os.path.basename(path)[:-4]

    for node in root.walk():
        for pn, pv in node.props:
            # ---- Font.Charset -> GB2312 so CJK renders through GDI font mapping
            if pn == 'Font.Charset' and pv.kind == 'ident':
                if pv.data in ('DEFAULT_CHARSET', 'ANSI_CHARSET'):
                    pv.data = 'GB2312_CHARSET'
                    stats['charset'] += 1

            if pn not in TEXT_PROPS:
                continue

            # ---- multi-line memo (help text)
            if pn == 'Lines.Strings' and pv.kind == 'list':
                if form == 'TFORMALTAZ' and node.name == 'Memo1':
                    vals = [dfmlib.Value('str', s, VA_WSTRING) for s in ALTAZ_MEMO]
                    pv.data = vals
                    stats['memo'] += 1
                continue

            if pv.kind != 'str':
                continue
            # never rewrite the contents of data-bearing edit controls
            if pn == 'Text' and node.cls in DATA_TEXT_CLASSES:
                continue

            if pv.data in T:
                set_str(pv, T[pv.data])
                stats['translated'] += 1
                stats.setdefault('hits', []).append((form, node.name, pn, pv.data))

    out = dfmlib.serialize(root)
    # verify the result re-parses and matches
    re_root = dfmlib.parse(out)
    assert dfmlib.serialize(re_root) == out, f"re-serialize mismatch for {path}"

    os.makedirs('dfm_cn', exist_ok=True)
    outpath = os.path.join('dfm_cn', os.path.basename(path))
    open(outpath, 'wb').write(out)
    return out


if __name__ == '__main__':
    stats = {'translated': 0, 'charset': 0, 'memo': 0}
    for f in sorted(glob.glob('dfm/*.dfm')):
        before = os.path.getsize(f)
        apply(f, stats)
        after = os.path.getsize(f.replace('dfm/', 'dfm_cn/'))
        print(f"  {os.path.basename(f):24s} {before:8d} -> {after:8d}")

    print(f"\ntranslated={stats['translated']}  charset-fixed={stats['charset']}  memos={stats['memo']}")

    # report translated strings that got longer in display width (rough check)
    print("\n=== width warnings (CJK counts as 2 columns) ===")
    warn = 0
    for form, obj, prop, cn in stats.get('hits', []):
        en = None
        for k, v in T.items():
            if v == cn:
                en = k
                break
        if en is None:
            continue
        w_en = sum(2 if ord(c) > 127 else 1 for c in en)
        w_cn = sum(2 if ord(c) > 127 else 1 for c in cn)
        if w_cn > w_en:
            print(f"  {form}/{obj}.{prop}: {w_en} -> {w_cn}  {cn!r}")
            warn += 1
    print(f"  {warn} longer-than-original strings")

    json.dump(stats.get('hits', []), open('applied.json', 'w'), ensure_ascii=False, indent=1)

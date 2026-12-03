import glob, dfmlib

for f in sorted(glob.glob('dfm/*.dfm')):
    form = f.split('/')[-1][:-4].replace('TFORM', '')
    root = dfmlib.parse(open(f, 'rb').read())
    for node in root.walk():
        for pn, pv in node.props:
            if pn != 'Lines.Strings':
                continue
            lines = []
            if pv.kind == 'list':
                for it in pv.data:
                    if it.kind == 'str':
                        lines.append(it.data)
                    elif it.kind == 'list':
                        for j in it.data:
                            if j.kind == 'str':
                                lines.append(j.data)
            print(f"--- {form} / {node.name} ({node.cls}) : {len(lines)} lines ---")
            for i, l in enumerate(lines):
                print(f"   {i:2d}| {l}")
            print()

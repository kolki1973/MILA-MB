#!/usr/bin/env python3
"""Compare mb calls with registered Lua API in DCSS source release archives."""
from pathlib import Path
import re,tarfile,json,datetime,collections,argparse
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("archive", type=Path, help="Official DCSS source tar archive")
parser.add_argument("--out",type=Path,default=root/"diagnostics"/"api-scan-0.35")
args=parser.parse_args()
archive=args.archive
calls=collections.defaultdict(list)
for p in [root/'mb.lua']:
    for n,line in enumerate(p.read_text(errors='replace').splitlines(),1):
        if line.lstrip().startswith('--'): continue
        for obj,fn in re.findall(r'\b(you|crawl|items|view|travel|spells|monster)\.([A-Za-z_]\w*)\s*\(',line):
            calls[(obj,fn)].append(f'{p.name}:{n}')
mapping={'you':['l-you.cc'],'crawl':['l-crawl.cc'],'items':['l-item.cc','l-items.cc'],'view':['l-view.cc'],'travel':['l-travel.cc'],'spells':['l-spells.cc'],'monster':['l-mons.cc','l-moninf.cc']}
api=collections.defaultdict(set)
with tarfile.open(archive,'r:*') as tar:
    members={Path(m.name).name:m for m in tar if '/source/' in m.name and m.name.endswith('.cc')}
    for mod,names in mapping.items():
        for name in names:
            if name not in members:continue
            data=tar.extractfile(members[name]).read().decode('utf-8','replace')
            for reg in re.finditer(r'\{\s*"([A-Za-z_]\w*)"\s*,\s*[A-Za-z_]\w*\s*\}',data):
                api[mod].add(reg.group(1))
out=args.out
out.mkdir(parents=True,exist_ok=True)
records=[{'call':f'{mod}.{fn}','registered':fn in api[mod], 'references':refs} for (mod,fn),refs in sorted(calls.items())]
(out/'source-api-report.json').write_text(json.dumps({'archive':str(archive),'results':records},indent=2)+'\n')
lines=['# MB35 registered API comparison','',f'Archive: {archive}','',f'Checked: {len(records)} distinct calls. Matched: {sum(x["registered"] for x in records)}.','', '**Attention:** Static approximation: some Lua bindings are registered elsewhere or injected dynamically. Missing registration is a review candidate, not definite breakage.','', '## REVIEW: no registration found']
lines += [f'- `{r["call"]}()` at {", ".join(r["references"][:5])}' for r in records if not r['registered']]
lines += ['','## REGISTERED']
lines += [f'- `{r["call"]}()`' for r in records if r['registered']]
(out/'source-api-report.md').write_text('\n'.join(lines)+'\n')
print(f'Checked {len(records)} calls; {sum(x["registered"] for x in records)} registered matches; {len(records)-sum(x["registered"] for x in records)} review candidates')
print(out/'source-api-report.md')

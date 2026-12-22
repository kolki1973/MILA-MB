#!/usr/bin/env python3
"""Read-only static inventory of mb -> DCSS Lua calls. No game state touched."""
import argparse, collections, datetime, pathlib, re, json
ROOT = pathlib.Path(__file__).resolve().parent
PAT = re.compile(r'\b(you|crawl|items|view|travel|spells|monster)\.([A-Za-z_]\w*)\s*\(')
FIELD = re.compile(r'\b(you|crawl|items|view|travel|spells|monster)\.([A-Za-z_]\w*)\b')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=pathlib.Path,default=ROOT/'mb.lua')
    ap.add_argument('--docs',type=pathlib.Path,required=True)
    ap.add_argument('--out',type=pathlib.Path,default=ROOT/'diagnostics'/'api-scan-0.35')
    args=ap.parse_args()
    if not args.source.exists(): ap.error('source missing')
    args.out.mkdir(parents=True,exist_ok=True)
    calls=collections.defaultdict(list)
    for path in ([args.source] if args.source.is_file() else sorted(args.source.glob('*.lua'))):
        for line_number,line in enumerate(path.read_text(errors='replace').splitlines(),1):
            if line.lstrip().startswith('--'): continue
            for obj,method in PAT.findall(line):
                calls[(obj,method)].append(f'{path.name}:{line_number}')
    docs='\\n'.join(p.read_text(errors='replace') for p in args.docs.rglob('*.lua')) if args.docs.exists() else ''
    rows=[]
    for (obj,method),refs in sorted(calls.items()):
        found=bool(re.search(r'\b'+re.escape(obj)+r'\.'+re.escape(method)+r'\b',docs))
        rows.append({'call':f'{obj}.{method}', 'occurrences':len(refs), 'locations':refs, 'documented_in_installed_dlua':found})
    stamp=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    meta={'created':stamp,'source':str(args.source),'docs':str(args.docs),'note':'Docs only have partial coverage. Undocumented does NOT mean removed; documented does NOT prove runtime availability. Static scan cannot check semantics or return values.','unique_calls':len(rows),'documented':sum(r['documented_in_installed_dlua'] for r in rows)}
    (args.out/'report.json').write_text(json.dumps({'metadata':meta,'calls':rows},indent=2,ensure_ascii=False)+'\n')
    lines=['# mb API static scan',f"Generated: {stamp}",f"Unique direct calls: {len(rows)}",f"Names appearing in installed dlua docs: {meta['documented']}",'','**Warning:** Not found in local docs does NOT mean broken. This is a triage inventory, not an API validator.','','## Review first: names absent from installed documentation']
    lines += [f"- `{r['call']}()` ({r['occurrences']} times): {', '.join(r['locations'][:8])}" for r in rows if not r['documented_in_installed_dlua']]
    lines += ['','## Names appearing in installed documentation']
    lines += [f"- `{r['call']}()` ({r['occurrences']} times)" for r in rows if r['documented_in_installed_dlua']]
    (args.out/'report.md').write_text('\n'.join(lines)+'\n')
    print(f"Scan complete: {len(rows)} unique calls; {meta['documented']} referenced in local dlua sources")
    print(args.out/'report.md')
if __name__=='__main__': main()

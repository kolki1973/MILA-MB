"""Verify public API names in a real, isolated DCSS 0.35 character."""
from pathlib import Path
import os, re, time, pexpect
root=Path(__file__).resolve().parents[1]
base=root/"diagnostics"/("api-runtime-"+str(time.time_ns()))
base.mkdir(parents=True)
for name in ("saves","morgue","macros","home"): (base/name).mkdir()
source=(root/"mb.lua").read_text()
calls=sorted(set(re.findall(r"\b(you|crawl|items|view|travel|spells|monster)\.([A-Za-z_]\w*)\s*\(", "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("--")))))
entries="\n".join(f'    if type({mod}.{fn}) ~= "function" then table.insert(missing,"{mod}.{fn}") end' for mod,fn in calls)
probe="\nfunction mb_test_api()\n    local missing = {}\n"+entries+"\n    if #missing == 0 then crawl.mpr(\"MB_API_PASS "+str(len(calls))+"\") else crawl.mpr(\"MB_API_MISSING \"..table.concat(missing,\",\")) end\nend\n>\n"
(base/"probe.lua").write_text(source.rstrip()[:-1]+probe)
settings=(root/"mb.rc").read_text().replace("include = mb.lua","include = probe.lua")
(base/"mb.rc").write_text(settings+"\nmacros += M \\{F8} ===mb_test_api\n")
env=dict(os.environ, HOME=str(base/"home"),TERM="xterm",LANG="C.UTF-8")
for k in ("CRAWL_DIR","CRAWL_RC","CRAWL_NAME"): env.pop(k,None)
args=["-dir",str(base),"-rcdir",str(base),"-rc",str(base/"mb.rc"),"-morgue",str(base/"morgue"),"-macro",str(base/"macros"),"-name","APITest35","-no-player-bones","-lua-max-memory","128","-species","Minotaur","-background","Hunter","-seed","17792787455577921204"]
print("TEST_DIR",base,flush=True)
p=pexpect.spawn(os.environ.get("CRAWL_CONSOLE_BIN","crawl-ncurses-0.35"),args,cwd=str(base),env=env,encoding="utf-8",codec_errors="replace",dimensions=(35,140),timeout=15)
with (base/"terminal.log").open("w") as log:
    p.logfile_read=log
    try:
        p.expect(r"PLANNING D:1-5|MILA-MB 0\.35 loaded",timeout=60)
        p.send("\x1b[19~")
        result=p.expect([r"MB_API_PASS (\d+)",r"MB_API_MISSING [^\r\n\x1b]+",r"(?i)lua error",pexpect.EOF,pexpect.TIMEOUT],timeout=20)
        assert result==0,repr(p.after)
        assert int(p.match.group(1))==len(calls)
        print(f"PASS {len(calls)} direct Lua API calls are actual public functions",flush=True)
        p.sendcontrol("s")
        m=p.expect([r"(?i)save.*(yes|no|y/n|y or n)",r"(?i)save.*quit",pexpect.EOF,pexpect.TIMEOUT],timeout=10)
        if m in (0,1):
            p.send("Y");p.expect(pexpect.EOF,timeout=10)
        elif m==3: raise RuntimeError("Save did not exit")
    finally: p.close(force=True)

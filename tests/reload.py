"""Reload the isolated smoke-test save using the uninstrumented MB runtime."""
from pathlib import Path
import os,re,sys,shutil,pexpect,time
root=Path(__file__).resolve().parents[1]
base=Path(sys.argv[1]).resolve()
assert base.parent==root/"diagnostics" and base.name.startswith("smoke-")
assert (base/"mb.rc.persist").is_file() and (base/"saves"/"Mila.cs").is_file()
shutil.copyfile(root/"mb.lua",base/"mb.lua")
rc=base/"mb.rc"
rc.write_text(rc.read_text().replace("include = probe.lua","include = mb.lua"))
env=dict(os.environ,HOME=str(base/"home"),TERM="xterm",LANG="C.UTF-8")
for k in ("CRAWL_DIR","CRAWL_RC","CRAWL_NAME"): env.pop(k,None)
args=["-dir",str(base),"-rcdir",str(base),"-rc",str(rc),"-morgue",str(base/"morgue"),"-macro",str(base/"macros"),"-name","Mila","-no-player-bones","-lua-max-memory","128"]
p=pexpect.spawn(os.environ.get("CRAWL_CONSOLE_BIN","crawl-ncurses-0.35"),args,cwd=str(base),env=env,encoding="utf-8",codec_errors="replace",dimensions=(35,140),timeout=10)
with (base/"reload-terminal.log").open("w") as log:
    p.logfile_read=log
    try:
        # Wait until the game has displayed the restored floor.
        p.expect(r"PLANNING D:1-5",timeout=20)
        time.sleep(0.5)
        p.send("\x1b[18~")
        p.expect(r"[Mm][Bb] diag: auto=(?:false|nil)[^\r\n\x1b]*turn=(\d+)",timeout=20)
        t=int(p.match.group(1))
        assert t>=1000,t
        print("PASS uninstrumented MB load, F7, restored turn",t,flush=True)
        p.sendcontrol("s")
        m=p.expect(["(?i)save.*(yes|no|y/n|y or n)","(?i)save.*quit",pexpect.EOF,pexpect.TIMEOUT],timeout=10)
        if m in (0,1):
            p.send("Y")
            p.expect(pexpect.EOF,timeout=10)
        elif m==3:
            raise RuntimeError("Save did not exit")
    finally:
        p.close(force=True)

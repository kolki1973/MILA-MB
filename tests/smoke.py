"""Isolated DCSS integration test: real F6/F7 macros, pause/resume and save."""
from pathlib import Path
import os,sys,time,pexpect,subprocess
root=Path(__file__).resolve().parents[1]
base=root/"diagnostics"/("smoke-"+str(time.time_ns()))
base.mkdir(parents=True)
for name in ("saves","morgue","macros","home"):
    (base/name).mkdir()
settings=(root/"mb.rc").read_text()
settings=settings.replace(": DELAYED = true",": DELAYED = false").replace(": COROUTINE_THROTTLE = true",": COROUTINE_THROTTLE = false").replace("explore_delay = 20","explore_delay = -1").replace("view_delay = 20","view_delay = 0").replace("include = mb.lua","include = probe.lua")
(base/"mb.rc").write_text(settings)
probe=r'''
local original_ready=ready
local original_f6=mb_toggle_control
local original_f7=mb_show_status
local stage=0
local origin=nil
local previous_turn=-1
local same_turn=0
function mb_toggle_control()
    original_f6()
    crawl.take_note("MB_TEST_F6 auto="..tostring(mb.automatic))
    crawl.mpr("MB_TEST_F6_"..tostring(mb.automatic))
end
function mb_show_status()
    original_f7()
    crawl.mpr("MB_TEST_F7_OK")
end
function ready()
    local t=you.turns()
    if mb.initialized and origin==nil then origin=t end
    if t==previous_turn then same_turn=same_turn+1
    else previous_turn=t; same_turn=0 end
    if mb.abort or (mb.automatic and same_turn>=1000) then
        mb.automatic=false
        crawl.mpr("MB_TEST_ABORT")
        return
    end
    if mb.initialized and mb.automatic and origin and stage<2 then
        local limit=(stage==0 and 300 or 1000)
        if t>=origin+limit then
            stage=stage+1
            startstop()
            local hp,maxhp=you.hp()
            crawl.take_note("MB_TEST_STAGE_"..stage.." "..you.where().." t="..t.." HP="..hp.."/"..maxhp)
            crawl.mpr("MB_TEST_STAGE_"..stage.." "..you.where().." t="..t.." HP="..hp.."/"..maxhp)
            return
        end
    end
    original_ready()
end
>
'''
(base/"probe.lua").write_text((root/"mb.lua").read_text().rstrip()[:-1]+probe)
env=dict(os.environ,HOME=str(base/"home"),TERM="xterm",LANG="C.UTF-8")
for k in ("CRAWL_DIR","CRAWL_RC","CRAWL_NAME"): env.pop(k,None)
args=["-dir",str(base),"-rcdir",str(base),"-rc",str(base/"mb.rc"),"-morgue",str(base/"morgue"),"-macro",str(base/"macros"),"-name","Mila","-no-player-bones","-lua-max-memory","128","-species","Minotaur","-background","Hunter","-seed","17792787455577921204"]
print("TEST_DIR",base,flush=True)
p=pexpect.spawn(os.environ.get("CRAWL_CONSOLE_BIN","crawl-ncurses-0.35"),args,cwd=str(base),env=env,encoding="utf-8",codec_errors="replace",dimensions=(35,140),timeout=15,searchwindowsize=16384,maxread=4096)
with (base/"terminal.log").open("w") as log:
    p.logfile_read=log
    def wait(pattern,limit=90):
        deadline=time.monotonic()+limit
        while time.monotonic()<deadline:
            m=p.expect([pattern,"MB_TEST_ABORT","(?i)mb stopped:","(?i)press (?:any key|enter|space)","(?i)choose (?:a|your)","--more--","Press Esc to close",pexpect.TIMEOUT,pexpect.EOF],timeout=min(15,max(1,deadline-time.monotonic())))
            if m==0:
                print("OK",p.match.group(0),flush=True)
                return
            if m in (1,2,8): raise RuntimeError("Engine failed: "+repr(p.before[-1000:]))
            if m in (3,5): p.send(" ")
            elif m==4: p.send("\r")
            elif m==6: p.send("\x1b")
        raise RuntimeError("Timeout waiting for "+pattern+": "+repr(p.before[-1000:]))
    try:
        wait(r"PLANNING D:1-5|MILA-MB 0\.35 loaded",40)
        p.send("\x1b[18~")
        wait("MB_TEST_F7_OK",20)
        p.send("\x1b[17~")
        wait(r"MB_TEST_STAGE_1 [^\r\n\x1b]+",120)
        p.send("\x1b[18~")
        wait("MB_TEST_F7_OK",20)
        p.send("\x1b[17~")
        wait(r"MB_TEST_STAGE_2 [^\r\n\x1b]+",160)
        # Save only the isolated test game.
        p.sendcontrol("s")
        m=p.expect(["(?i)save.*(yes|no|y/n|y or n)","(?i)save.*quit",pexpect.EOF,pexpect.TIMEOUT],timeout=10)
        if m in (0,1):
            p.send("Y")
            p.expect(pexpect.EOF,timeout=10)
        elif m==3:
            raise RuntimeError("Save did not exit")
        persist=base/"mb.rc.persist"
        assert persist.is_file(),"Isolated persistent memory not written"
        subprocess.run(["luajit","-b",str(persist),"/dev/null"],check=True)
        assert any((base/"saves").glob("*.cs")),"Isolated save missing"
        print("PASS: actual F7, F6, pause/resume, 1000 turns and persisted save",flush=True)
    finally:
        p.close(force=True)

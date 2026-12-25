"""Actual DCSS 0.35 quiver verification, in a disposable wizard character."""
from pathlib import Path
import os,pexpect,time,re
root=Path(__file__).resolve().parents[1]
base=root/"diagnostics"/("quiver-engine-"+str(time.time_ns()))
base.mkdir()
for name in ("saves","morgue","macros","home"): (base/name).mkdir()
settings=(root/"mb.rc").read_text().replace(": DELAYED = true",": DELAYED = false").replace(": COROUTINE_THROTTLE = true",": COROUTINE_THROTTLE = false").replace("include = mb.lua","include = probe.lua")
probe=r'''
local testco, pending
local function wand()
    for i in inventory_iter() do
        if i.class(true)=="wand" and i.subtype()=="flame" then return i end
    end
end
local function target()
    for p in radius_iter(const.origin) do
        local info=monster.get_monster_at(p.x,p.y)
        if info and you.see_cell_no_trans(p.x,p.y) then
            local mon=Monster:new(info)
            if mon:name()=="yak" then return p end
        end
    end
end
local function resume_test()
    local ok,res=coroutine.resume(testco)
    if not ok then crawl.mpr("QUIVER_TEST_ERROR "..tostring(res)); testco=nil;pending=nil;return end
    if coroutine.status(testco)=="dead" then
        testco=nil
        crawl.mpr("QUIVER_TEST_ACTION "..tostring(res))
    end
end
function mb_test_wand()
    local w,p=wand(),target()
    if not w or not p then crawl.mpr("QUIVER_TEST_MISSING");return end
    pending={mode="wand",turn=you.turns(),charges=w.plus}
    crawl.mpr("QUIVER_TEST_WAND_BEGIN charges="..tostring(w.plus))
    testco=coroutine.create(function()return evoke_targeted_item(w,p,true)end)
    resume_test()
end
function mb_test_bow()
    local w,p=wand(),target()
    if not w or not p then crawl.mpr("QUIVER_TEST_MISSING");return end
    local q=items.fired_item()
    if not q or q.class(true)~="wand" then crawl.mpr("QUIVER_TEST_WRONG_PRECONDITION");return end
    pending={mode="bow",turn=you.turns(),charges=w.plus}
    crawl.mpr("QUIVER_TEST_BOW_BEGIN charges="..tostring(w.plus))
    crawl.mpr("QUIVER_TEST_ACTION "..tostring(shoot_launcher(p,true)))
end
local orig_ready=ready
function ready()
    if testco then resume_test();return end
    if pending and you.turns()>pending.turn then
        local w=wand()
        local delta=pending.charges-(w and w.plus or 0)
        crawl.mpr("QUIVER_TEST_RESULT "..pending.mode.." delta="..delta)
        pending=nil
    end
    orig_ready()
end
>
'''
(base/"probe.lua").write_text((root/"mb.lua").read_text().rstrip()[:-1]+probe)
(base/"mb.rc").write_text(settings+"\nmacros += M \\{F8} ===mb_test_wand\nmacros += M \\{F9} ===mb_test_bow\n")
env=dict(os.environ,HOME=str(base/"home"),TERM="xterm",LANG="C.UTF-8")
for k in ("CRAWL_DIR","CRAWL_RC","CRAWL_NAME"): env.pop(k,None)
args=["-dir",str(base),"-rcdir",str(base),"-rc",str(base/"mb.rc"),"-morgue",str(base/"morgue"),"-macro",str(base/"macros"),"-name","Quivertest","-no-player-bones","-lua-max-memory","128","-species","Minotaur","-background","Hunter","-seed","17792787455577921204","-wizard"]
print("TEST_DIR",base,flush=True)
p=pexpect.spawn(os.environ.get("CRAWL_CONSOLE_BIN","/usr/local/bin/crawl-ncurses-0.35"),args,cwd=str(base),env=env,encoding="utf-8",codec_errors="replace",dimensions=(35,160),timeout=10,searchwindowsize=16384,maxread=4096)
with (base/"terminal.log").open("w") as log:
 p.logfile_read=log
 def wait(pattern,limit=20):
  deadline=time.monotonic()+limit
  while time.monotonic()<deadline:
   m=p.expect([pattern,r"(?i)lua error|QUIVER_TEST_ERROR|QUIVER_TEST_MISSING|QUIVER_TEST_WRONG_PRECONDITION",r"--more--",pexpect.TIMEOUT,pexpect.EOF],timeout=3)
   if m==0: print("OK",p.match.group(0),flush=True);return p.match
   if m==2: p.send(" ")
   if m in (1,4): raise RuntimeError(repr(p.before[-1000:])+repr(p.after))
  raise RuntimeError("waiting for "+pattern+": "+repr(p.before[-800:]))
 try:
  wait("MILA-MB 0.35 loaded|PLANNING D:1-5",40)
  p.send("&")
  m=p.expect([r"(?i)Do you really want to enter wizard mode",r"(?i)wizard command"],timeout=10)
  if m==0:p.send("wiz\r");time.sleep(.25)
  p.send("%")
  wait("Enter name of item")
  p.send("wand of flame\r");time.sleep(.4);p.send(",");time.sleep(.4)
  p.send("&i");time.sleep(.4)
  p.send("&m")
  wait("Enter monster name")
  p.send("yak\r");time.sleep(.4)
  p.send("\x1b[19~")
  wait("QUIVER_TEST_WAND_BEGIN charges=")
  wait("QUIVER_TEST_RESULT wand delta=1")
  p.send("Q")
  time.sleep(.3)
  p.send("b")
  time.sleep(.3)
  p.send("\x1b[20~")
  wait("QUIVER_TEST_BOW_BEGIN charges=")
  wait("QUIVER_TEST_RESULT bow delta=0")
  print("PASS real wand selection and charge use; primary bow shot leaves quivered wand unchanged",flush=True)
 finally:
  p.close(force=True)

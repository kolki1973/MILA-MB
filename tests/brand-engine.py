"""Exercise the actual DCSS Brand Weapon callback in an isolated wizard game."""
from pathlib import Path
import os,pexpect,time,re
root=Path(__file__).resolve().parents[1]
base=root/"diagnostics"/("brand-engine-"+str(time.time_ns()))
base.mkdir(parents=True)
for name in ("saves","morgue","macros","home"): (base/name).mkdir()
settings=(root/"mb.rc").read_text().replace(": DELAYED = true",": DELAYED = false").replace(": COROUTINE_THROTTLE = true",": COROUTINE_THROTTLE = false").replace("explore_delay = 20","explore_delay = -1").replace("view_delay = 20","view_delay = 0").replace("include = mb.lua","include = probe.lua")
(base/"mb.rc").write_text(settings)
probe=r'''
-- Operate the real plan and callback in the freshly spawned test character.
function mb_test_brand()
    reset_cached_turn_data(true)
    local w=mila_rebrandable_launcher()
    if not w then crawl.mpr("MB_BRAND_TEST_NO_WEAPON"); return end
    local stock=mila_consumable_count("scroll:brand weapon")
    crawl.mpr("MB_BRAND_TEST_INPUT "..w.name().." stock="..stock)
    if not plan_rebrand_active_ranged_weapon() then
        crawl.mpr("MB_BRAND_TEST_PLAN_REFUSED")
    end
end
local orig_ready=ready
function ready()
    local pending=mb.mila_rebrand_pending
    orig_ready()
    if pending and not mb.mila_rebrand_pending then
        local w=mila_rebrandable_launcher()
        local remaining=mila_consumable_count("scroll:brand weapon")
        crawl.mpr("MB_BRAND_TEST_RESULT "..(w and w.name() or "missing").." stock="..remaining)
    end
end
>
'''
(base/"probe.lua").write_text((root/"mb.lua").read_text().rstrip()[:-1]+probe)
# Add one test-only macro; production config and character unaffected.
(base/"mb.rc").write_text(settings+"\nmacros += M \\{F8} ===mb_test_brand\n")
env=dict(os.environ,HOME=str(base/"home"),TERM="xterm",LANG="C.UTF-8")
for k in ("CRAWL_DIR","CRAWL_RC","CRAWL_NAME"): env.pop(k,None)
args=["-dir",str(base),"-rcdir",str(base),"-rc",str(base/"mb.rc"),"-morgue",str(base/"morgue"),"-macro",str(base/"macros"),"-name","Brandtest","-no-player-bones","-lua-max-memory","128","-species","Minotaur","-background","Hunter","-seed","17792787455577921204","-wizard"]
print("TEST_DIR",base,flush=True)
p=pexpect.spawn(os.environ.get("CRAWL_CONSOLE_BIN","crawl-ncurses-0.35"),args,cwd=str(base),env=env,encoding="utf-8",codec_errors="replace",dimensions=(35,160),timeout=12,searchwindowsize=16384,maxread=4096)
with (base/"terminal.log").open("w") as log:
 p.logfile_read=log
 def wait(pattern,limit=20):
  deadline=time.monotonic()+limit
  while time.monotonic()<deadline:
   m=p.expect([pattern,r"(?i)lua error",r"--more--",pexpect.TIMEOUT,pexpect.EOF],timeout=5)
   if m==0: print("OK",p.match.group(0),flush=True);return p.match
   if m==2: p.send(" ")
   if m in (1,4): raise RuntimeError(repr(p.before[-1000:]))
  raise RuntimeError("waiting for "+pattern+": "+repr(p.before[-800:]))
 def create(obj,first=False):
  p.send("&")
  if first:
   m=p.expect([r"(?i)Do you really want to enter wizard mode",r"(?i)wizard command"],timeout=10)
   if m==0: p.send("wiz\r"); time.sleep(.25)
  p.send("%")
  wait("Enter name of item")
  p.send(obj+"\r")
  time.sleep(.25)
  p.send(",")
  time.sleep(.3)
 try:
  wait("MILA-MB 0.35 loaded|PLANNING D:1-5",40)
  create("longbow",True)
  create("scroll of brand weapon")
  create("scroll of brand weapon")
  p.send("&i");time.sleep(.4)
  # Starting weapon a, starting leather armour b, additional equipment letter
  # is read from the actual inventory menu, not guessed.
  p.send("i")
  letter=wait(r"([a-zA-Z]) - (?:a |the )?[+-]\d+ longbow").group(1)
  p.send("\x1b")
  p.send("w"+letter)
  wait(r"[+-]\d+ longbow")
  time.sleep(.5)
  p.send("\x1b[19~")
  wait(r"MB_BRAND_TEST_INPUT [^\r\n\x1b]+")
  wait(r"REBRAND ATTEMPT:")
  # The real game reads the selected scroll and invokes the real callback.
  # Macro processing returns to ready(), which verifies the brand and stock.
  result=wait(r"REBRAND CONFIRMED: [^\r\n\x1b]+",25).group(0)
  assert "stock=1" in result,result
  p.send("\x1b[19~")
  wait(r"MB_BRAND_TEST_PLAN_REFUSED",10)
  print("PASS real engine scroll consumption, equipped longbow brand changed, reserve preserved",flush=True)
 finally:
  p.close(force=True)


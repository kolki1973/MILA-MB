"""Focused Oklob loop and safe corrosion-ring regression (no game state modified)."""
from pathlib import Path
import re, subprocess
source=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names=["mila_oklob_active","mila_oklob_observe","plan_mila_oklob_ring"]
functions=[]
for name in names:
    m=re.search(r"^function "+name+r"\([^\n]*\).*?^end\n",source,re.M|re.S)
    assert m, name
    functions.append(m.group())
harness=r'''
local n=0
local function check(x,msg) n=n+1; assert(x,msg) end
local turn,hp,maxhp,corrosion=1,100,100,0
local visible,seen_empty,build=true,false,true
local active_ring=0
local notes,excludes,clears,action={},0,0,nil
where,where_branch="D:7","D"
mb={map_pos={x=0,y=0},enemy_list={},los_radius=7,position_is_safe=true}
c_persist={exclusions={}}
function mila_fire_build() return build end
function hash_position(p) return p.x*160+p.y end
function unhash_position(h) local x=math.floor(h/160+0.5);return {x=x,y=h-x*160} end
function position_sum(a,b) return {x=a.x+b.x,y=a.y+b.y} end
function position_difference(a,b) return {x=a.x-b.x,y=a.y-b.y} end
function supdist(p) return math.max(math.abs(p.x),math.abs(p.y)) end
function say(s) notes[#notes+1]=s end
you={turns=function() return turn end,hp=function() return hp,maxhp end,
 corrosion=function() return corrosion end, see_cell_no_trans=function() return seen_empty end,
 mesmerised=function() return false end, confused=function() return false end,teleporting=function() return false end,
 berserk=function() return false end,extra_resistant=function() return false end}
function has_exclusion_center_at(p) return (c_persist.exclusions[where] or {})[hash_position(p)] end
function exclude_position(p) excludes=excludes+1; c_persist.exclusions[where]=c_persist.exclusions[where] or {};c_persist.exclusions[where][hash_position(p)]=true end
travel={del_exclude=function() clears=clears+1 end}
local plant={name=function()return "oklob plant" end,is_stationary=function()return true end,is_summoned=function()return false end,pos=function()return {x=3,y=0} end}
local pink={name=function()return "orc warrior" end,is_stationary=function()return false end,is_summoned=function()return false end,pos=plant.pos}
local function obs(mon,h,c,empty)
 turn=turn+1;hp=h;corrosion=c or 0;seen_empty=empty or false;mb.enemy_list=mon and {mon} or {};mila_oklob_observe(false)
end
function hp_is_full()return hp==maxhp end
function invisible_ambush_active()return false end
function mila_actual_resistance()return active_ring end
local ev={letter="a",name=function()return "+5 ring of evasion" end}
local fire={letter="b",name=function()return "ring of fire resistance" end}
local corr={letter="c",name=function()return "ring of resist corrosion" end}
local function iter(t) local i=0;return function()i=i+1;return t[i] end end
function equipped_slot_iter()return iter({ev,fire})end
function inventory_slot_iter()return iter({ev,fire,corr})end
function slot_max_items()return 2 end
function item_property(p,x)return x==corr and 1 or 0 end
function mila_resistance_upgrade_score(_,old,new,req)
 check(req.rCorr==1,"uses targeted requirement")
 return old==fire and new==corr and 400 or nil
end
function item_letter(i)return i.letter end
function magic(s)action=s end
'''
tests=r'''
obs(pink,70);obs(nil,70)
check(not mila_oklob_active(),"other enemies not tracked")
obs(plant,100);obs(nil,100)
check(mila_oklob_active(),"known Oklob retained")
check(not mila_oklob_active(true),"harmless encounter not deferred")
check(not plan_mila_oklob_ring() or action=="Pcb","only legal swap")
action=nil;mb.danger_in_los=true
check(not plan_mila_oklob_ring(),"not in danger")
mb.danger_in_los=false
obs(plant,100);obs(plant,76,4);obs(nil,76)
check(not plan_mila_oklob_ring(),"not before recovery")
obs(nil,100);turn=turn+60
check(plan_mila_oklob_ring() and action=="Pcb","safe rCorr swap keeps EV")
check(not plan_mila_oklob_ring(),"no repeat in same turn")
active_ring=1
obs(plant,100);obs(plant,75);obs(nil,75)
check(excludes==0,"no premature exclusion")
obs(plant,100);obs(plant,78);obs(nil,78)
local r=mb.mila_oklob.records[480]
check(r.failed==3,"three hurt retreats")
mila_oklob_observe(false)
check(r.failed==3,"same turn cannot increment")
obs(plant,100)
check(excludes==1 and mila_oklob_active(true),"deferred on fourth contact")
obs(plant,80)
check(excludes==1,"no duplicate exclusion")
obs(nil,100,0,true)
check(clears==1 and not mila_oklob_active(),"clear only on visible empty position")
obs(plant,100)
where="D:8";obs(nil,100)
check(not mila_oklob_active(),"floor change resets target")
obs(plant,100);turn=turn-10;mila_oklob_observe(false)
check(mb.mila_oklob.records[480].failed==0,"rewind resets counters")
build=false;obs(plant,100)
check(not mila_oklob_active(),"other builds unchanged")
print("PASS "..n.." Oklob regression assertions")
'''
subprocess.run(["luajit","-"],input=harness+"\n"+"\n".join(functions)+"\n"+tests,text=True,check=True)


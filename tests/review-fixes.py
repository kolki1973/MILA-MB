"""Focused alpha.3 regression tests over extracted production functions."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="""shoot_launcher evoke_targeted_item teleport_pending mila_prune_future_memory
can_receive_okawaru_weapon plan_receive_okawaru_weapon can_receive_okawaru_armour
plan_receive_okawaru_armour choose_acquirement mila_identical_gear_limit redundant_gear_copy
want_ranged_weapon_pickup inventory_page free_inventory_slots weapon_min_delay weapon_delay
mila_retreat_severity mila_committed_retreat_step closest_adjacent_map_position
mila_oklob_active plan_clear_exclusions""".split()
code=[]
for n in names:
 m=re.search(r"^function "+n+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
 assert m,n
 code.append(m.group())
harness=r'''
local n=0
local function check(x,msg) n=n+1;assert(x,msg) end
local turn,level,tele,ability,inv=100,"D:5",false,true,{}
local hp,got_command,keys,quiver,selected,change_turn=50,nil,{},nil,nil,false
mb={position_is_safe=true}
c_persist={}
you={turns=function()return turn end,where=function()return level end,teleporting=function()return tele end,
 god=function()return "Okawaru" end,piety_rank=function()return 6 end,skill=function()return 14 end,
 strength=function()return 17 end,mutation=function()return 0 end,hp=function()return hp,100 end,
 caught=function()return false end,confused=function()return false end,mesmerised=function()return false end,
 constricted=function()return false end,status=function()return false end}
crawl={take_note=function()end,do_targeted_command=function(cmd,x,y,aim) got_command=cmd;return true end}
items={fired_item=function()return quiver end}
function say()end
function friendly_butterflies_visible()return false end
function magic(k) keys[#keys+1]=k end
function cell_string_from_position()return "test" end
function vector_move()return "l" end
function item_letter(i) return string.char(97+i.slot) end
function ability_available()return ability end
function can_invoke()return true end
function use_ability()return true end
function item(cls,name,slot,elec)
 return {class=function()return cls end,name=function()return name end,slot=slot,fully_identified=true,
 is_ranged=cls=="weapon",weap_skill=cls=="weapon" and "Ranged Weapons",elec=elec or 0,
 subtype=function()return name end,ego=function()return "normal" end,delay=17}
end
function iter(t) local i=0;return function()i=i+1;return t[i] end end
function inventory_iter()return iter(inv)end
function inventory_slot_iter()local a={}for _,i in ipairs(inv)do if i.is_ranged then a[#a+1]=i end end return iter(a)end
local bow=item("weapon","longbow",1)
local wand=item("wand","wand of flame",1) -- same menu letter as bow
function get_weapon()return bow end
local target={x=2,y=0}
quiver=wand
check(shoot_launcher(target,true) and got_command=="CMD_PRIMARY_ATTACK","launcher never fires quiver")
check(#keys==0,"launcher doesn't switch quiver")
check(not shoot_launcher({x=0,y=0},true),"self shot rejected")
function can_evoke()return true end
wand.plus=5
inv={bow,wand}
quiver=bow
check(evoke_targeted_item(wand,target,true) and keys[#keys]:sub(1,2)=="V"..item_letter(wand),"evoke selects wand-only menu even with shared bow letter")
check(not evoke_targeted_item(wand,target,true) and #keys==1,"once per turn")
turn=turn+1
inv={bow}
check(not evoke_targeted_item(wand,target,true),"missing wand rejected")
inv={bow,wand,item("misc","phial of floods",1)}
check(not evoke_targeted_item(wand,target,true),"ambiguous evocable letter rejected")
inv={bow,item("wand","wand of iceblast",1)}
check(not evoke_targeted_item(wand,target,true),"stale item identity rejected")
inv={bow,wand};wand.plus=0
check(not evoke_targeted_item(wand,target,true),"empty wand rejected")
wand.plus=5
check(not evoke_targeted_item(wand,{x=0,y=0},true),"self-targeted wand rejected")
turn=0
check(not teleport_pending(),"no phantom turn zero teleport")
mb.teleport_attempt_until=8
check(teleport_pending(),"real latch")
turn=9;check(not teleport_pending(),"latch expires")
turn=100
c_persist={okawaru_weapon_gifted=true,okawaru_armour_gifted=true}
check(can_receive_okawaru_weapon() and can_receive_okawaru_armour(),"engine overrides stale gift flags")
check(plan_receive_okawaru_weapon() and not can_receive_okawaru_weapon(),"gift attempt bounded")
check(plan_receive_okawaru_armour() and not can_receive_okawaru_armour(),"armour attempt bounded")
turn=101;ability=false
check(not can_receive_okawaru_weapon(),"engine no longer offers gift")
ability=true;check(can_receive_okawaru_weapon(),"new turn allows cancelled gift")
c_persist={mila_last_observed_turn=300,mila_shop_mapping_failed=true,mila_shop_mapping_failed_turn=250,
 mila_resupply_next_turn=500,mila_resupply_shop_retry={X=700},mila_supply_shops={past={turn=10},future={turn=180}},
 rejected_gear_names={foo=true}}
mila_prune_future_memory()
check(not c_persist.mila_shop_mapping_failed and not c_persist.mila_resupply_trip
 and not c_persist.mila_resupply_shop_retry and not c_persist.mila_resupply_next_turn,"rollback drops later purchase lock and retry")
check(c_persist.mila_supply_shops.past and not c_persist.mila_supply_shops.future,"dated facts pruned only in future")
check(c_persist.mila_last_observed_turn==turn and not c_persist.rejected_gear_names,"watermark and stale blacklist")
c_persist={mila_shop_mapping_failed=true,mila_shop_mapping_failed_turn=50,mila_resupply_next_turn=999}
mila_prune_future_memory()
check(c_persist.mila_shop_mapping_failed and not c_persist.mila_resupply_next_turn,"older safety lock preserved")
const={acquire={gizmo=4},inventory={equipped=1},duration={ignore=1}}
function inventory_equip()end
function equip_value(i)return i.val,i.val end
function best_acquirement_index()end
function mila_hunter_gear_allowed(i)return i.allowed~=false end
local offered={item("weapon","bad",1),item("weapon","good",2),item("weapon","better",3)}
offered[1].val=999;offered[1].allowed=false;offered[2].val=5;offered[3].val=10
items.acquirement_items=function()return offered end
check(choose_acquirement(1)==3 and mb.acquirement_pickup,"choose best permitted fallback")
offered[2].allowed=false;offered[3].allowed=false
check(choose_acquirement(1)==1 and mb.acquirement_pickup==false,"all unsuitable leave gift")
function equip_slot(i) if i.class()=="jewellery" then return i.name():find("ring") and "ring" or "amulet" end return i.class() end
function slot_max_items()return 2 end
function mila_fire_build()return true end
function item_property(p,i)return p=="rElec" and i.elec or 0 end
function weapon_value()return 20,30 end
function equipped_slot_iter(slot) return iter(slot=="weapon" and {bow} or {}) end
local arb=item("weapon","arbalest",3)
inv={bow,arb}
check(redundant_gear_copy(arb) and not want_ranged_weapon_pickup(arb),"owned launcher duplicate not picked up")
local elec=item("weapon","electric reserve",4,1)
check(want_ranged_weapon_pickup(elec),"first electric reserve retained")
local ring=item("jewellery","+5 ring of evasion",5)
inv={ring}
check(not redundant_gear_copy(ring),"second equal EV ring allowed")
inv={ring,ring}
check(redundant_gear_copy(ring),"third equal EV ring rejected")
local pois=item("jewellery","ring of poison resistance",5);inv={pois}
check(redundant_gear_copy(pois),"binary resistance duplicate rejected")
inv={}
for i=1,52 do inv[#inv+1]=bow end
for i=1,40 do inv[#inv+1]=item("potion","curing",1) end
for i=1,31 do inv[#inv+1]=item("scroll","fog",1) end
check(free_inventory_slots("gear")==0 and free_inventory_slots("potion")==4
 and free_inventory_slots("scroll")==4 and free_inventory_slots("evocable")==4 and free_inventory_slots()==4,
 "shared consumable capacity distinct from gear")
function contains_string_in(s,ts)for _,t in ipairs(ts)do if s:find(t,1,true)then return true end end return false end
max,min=math.max,math.min
local enc,hero,skill,armourskill=0,false,14,0
you.skill=function(s)return s=="Armour" and armourskill or skill end
function armour_evp()return enc end
function duration_active(k)return k=="heroism" and hero end
function have_duration()return false end
check(weapon_min_delay(bow)==7,"longbow mindelay")
check(weapon_delay(bow,1)==10,"untrained longbow delay")
enc=10
check(math.abs(weapon_delay(bow,1)-12)<0.00001,"encumbrance contributes 2 aut")
armourskill=15
check(math.abs(weapon_delay(bow,1)-(10+4/3))<0.00001,"Armour skill reduces penalty")
enc=0;hero=true;skill=27
local long=item("weapon","triple crossbow",5);long.delay=23
check(weapon_delay(long,1)==12,"heroism capped: conservative permanent skill delay")
hero=false
local o={danger=true,count=1,near=1,ranged=0,control=0,ratio=.72,loss=.20}
check(mila_retreat_severity(o)==2,"single heavy hitter serious early")
o.ratio=.49;check(mila_retreat_severity(o)==3,"single heavy hitter critical")
o.ratio=.92;o.loss=.05;check(mila_retreat_severity(o)==1,"ordinary single fight unchanged")
-- Exercise committed route with and without teleport in progress.
const.origin={x=0,y=0};where="D:5";where_depth=5;where_branch="D"
mb.map_pos=const.origin;mb.enemy_list={{can_melee_at=function(_,p)return p.x==0 end,pos=function()return {x=-1,y=0}end}};mb.danger_in_los=true
local step={x=1,y=0}
function mila_retreat_committed()return true end
view={feature_at=function()return "floor" end,in_known_map_bounds=function()return true end}
function feature_is_upstairs()return false end
function unable_to_use_stairs()return false end
function unable_to_move()return false end
function dangerous_to_move()return false end
function mila_retreat_stair_route()return {dest={x=5,y=0}},step,4 end
function get_monster_at()end
function emergency_retreat_step_ok()return true end
function emergency_retreat_step_risk(p)return p.x>0 and 1 or 12 end
function supdist(p)return math.max(math.abs(p.x),math.abs(p.y))end
function position_sum(a,b)return {x=a.x+b.x,y=a.y+b.y}end
function position_difference(a,b)return {x=a.x-b.x,y=a.y-b.y}end
function hash_position(p)return p.x*100+p.y end
function unhash_position(h)return {x=h/100,y=0}end
function position_difference(a,b)return {x=a.x-b.x,y=a.y-b.y}end
function move_to(p) return true end
function mila_retreat_stair_positions()return {}end
function mila_butterfly_retreat_swap()return false end
function get_flee_move()return nil end
function mila_prefer_dry_retreat()return nil end
function note()end
function state()mb.mila_committed_retreat={stage=2};turn=turn+1 end
tele=true;state()
check(mila_committed_retreat_step(),"active teleport permits lower-risk step")
step={x=-1,y=0};state()
check(not mila_committed_retreat_step(),"active teleport disallows riskier step")
tele=false;state();mb.teleport_attempt_until=turn+8
check(not mila_committed_retreat_step(),"cooldown alone still applies step risk")
step={x=1,y=0};state()
check(mila_committed_retreat_step(),"cooldown alone permits lower risk step")
function map_is_reachable_at()return true end
check(closest_adjacent_map_position(target)==target,"reachable map target returned")
-- Protect the exact Oklob center while releasing unrelated known exclusions.
mb.mila_oklob={level=where,records={[300]={deferred=true}}}
c_persist.exclusions={[where]={[300]=true,[500]=true}}
local cleared={}
travel={del_exclude=function(x,y)cleared[#cleared+1]=x end}
function update_map_cells()return {},0 end
function update_adjacent_floor()end
function update_distance_maps()end
function update_map_mode_search()end
check(plan_clear_exclusions() and #cleared==1 and cleared[1]==5,"unrelated exclusion cleared")
check(c_persist.exclusions[where][300] and not c_persist.exclusions[where][500],"Oklob preserved")
check(not plan_clear_exclusions(),"same-turn selective clear bounded")
print("PASS "..n.." alpha.3 targeted assertions")
'''
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/"test.lua"
 p.write_text("\n".join(code)+"\n"+harness)
 subprocess.run(["luajit",str(p)],check=True)

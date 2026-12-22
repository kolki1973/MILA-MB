from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="""reset_map_cache get_feature_map_positions plan_general_supply_shop_scan mila_rebrandable_launcher
mila_rebrand_durable mila_rebrand_reason plan_rebrand_active_ranged_weapon c_choose_brand_weapon mila_verify_rebrand""".split()
code=[]
for name in names:
 m=re.findall(r"^function "+name+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
 assert len(m)==1,name
 code.append(m[0])
assert "new_level = where ~= nil" in s
assert 'mila_verify_consumable()\n    mila_verify_rebrand()' in s
assert '{plan_rebrand_active_ranged_weapon, "rebrand_active_ranged_weapon"}' in s
harness=r'''
local n=0
function eq(a,b,msg) n=n+1; if a~=b then error("FAIL "..msg.." got="..tostring(a).." expected="..tostring(b),2) end end
function ok(a,msg) eq(not not a,true,msg) end
local turn=1000
local stock=2
local late,full,safe,consumed=true,true,true,false
local notes={}
function note(s) notes[#notes+1]=s end
function say(s) note(s) end
you={turns=function() return turn end,teleporting=function() return false end}
where,where_branch,where_depth,goal_status="D:7","D",7,"Explore"
mb={map_pos={x=0,y=0},position_is_safe=true,enemy_list={}}
c_persist={}
const={duration={ignore=0}}
function positions_equal(a,b) return a.x==b.x and a.y==b.y end
function hash_position(p) return 100*p.x+p.y end
function mila_recent_threat_near() return false end
function autoexplored_level() return true end
function unable_to_travel() return false end
function in_portal() return false end
function get_monster_at() return nil end
function map_is_reachable_at() return true end
function mila_shop_eligible_priority(key)
 if (mb.mila_shop_route_block[key] or 0)>turn then return nil end
 return 20
end
local locations={}
local function loc(x,y) return x..":"..y end
view={feature_at=function(x,y) return locations[loc(x+mb.map_pos.x,y+mb.map_pos.y)] or "floor" end}
local mode="normal"
function best_move_towards(pos)
 local dx=pos.x-mb.map_pos.x
 if mode=="loop" then return {dist=mb.map_pos.x==0 and 2 or 1,move={x=mb.map_pos.x==0 and 1 or -1,y=0}} end
 return {dist=math.abs(dx)-1,move={x=dx>0 and 1 or -1,y=0}}
end
function move_to(p,wait) eq(wait,false,"shop never waits in cloud"); mb.map_pos={x=mb.map_pos.x+p.x,y=mb.map_pos.y+p.y}; return true end
function setshops(xs)
 locations={}; feature_map_positions={enter_shop={}}
 for _,x in ipairs(xs) do
  local p={x=x,y=0}; locations[loc(x,0)]="enter_shop";feature_map_positions.enter_shop[hash_position(p)]=p
 end
end
function reset()
 mb={map_pos={x=0,y=0},position_is_safe=true,enemy_list={}}
 c_persist={};turn=1000;where="D:7";goal_status="Explore";mode="normal";notes={}
end
reset();setshops({5}); feature_map_positions.enter_shop[900]={x=9,y=0}
local ps=get_feature_map_positions({"enter_shop"})
eq(#ps,1,"discard ghost shop"); eq(feature_map_positions.enter_shop[900],nil,"ghost removed from index")
for i=1,5 do ok(plan_general_supply_shop_scan(),"normal detour "..i);turn=turn+1 end
eq(mb.map_pos.x,5,"arrives");eq(plan_general_supply_shop_scan(),false,"does not chase standing shop")
reset();setshops({5,-5});mode="loop"
for i=1,4 do ok(plan_general_supply_shop_scan(),"bounded loop step "..i);turn=turn+1 end
eq(plan_general_supply_shop_scan(),false,"A-B-A-B stopped")
ok(mb.mila_shop_scan_cooldown[where]>turn,"whole floor cooldown")
eq(plan_general_supply_shop_scan(),false,"other cascade call cannot restart")
where="D:8";mb.map_pos={x=0,y=0};setshops({5});mode="normal";ok(plan_general_supply_shop_scan(),"new floor independent")
reset();setshops({4,-4})
ok(plan_general_supply_shop_scan(),"tie picks deterministic target")
local target=mb.mila_shop_route.key
turn=turn+1
ok(plan_general_supply_shop_scan(),"second route step")
eq(mb.mila_shop_route.key,target,"sticky shop")
reset();setshops({5});mb.danger_in_los=true
eq(plan_general_supply_shop_scan(),false,"danger prevents shopping")
-- Cache parity ownership: transitioning onto a known waypoint must bind to
-- the destination cache even if no waypoint is newly allocated.
cache_parity=1;previous_where="D:6"
traversal_maps_cache={};exclusion_maps_cache={};adjacent_floor_maps_cache={}
distance_maps_cache={};feature_map_positions_cache={};item_map_positions_cache={};map_mode_searches_cache={}
local clears=0
function clear_map_cache(p,full)
 clears=clears+1;eq(full,true,"full cache invalidation")
 traversal_maps_cache[p]={};exclusion_maps_cache[p]={};adjacent_floor_maps_cache[p]={}
 distance_maps_cache[p]={};feature_map_positions_cache[p]={};item_map_positions_cache[p]={};map_mode_searches_cache[p]={}
end
reset_map_cache(true,false,false);eq(clears,1,"unknown cache owner invalidated")
local orig=feature_map_positions
reset_map_cache(false,false,false);eq(clears,1,"same floor cache kept")
where="D:9";reset_map_cache(true,false,false);eq(clears,2,"wrong floor cache invalidated")
ok(feature_map_positions~=orig,"no stale D:7 index")
-- Brand policy tests use the actual extracted decision and transaction.
local brand,sub,plus,delay,damage,artefact,equipped,identified="draining","longbow",3,10,12,false,true,true
local oldletter="a"
local w={ego=function() return brand end, subtype=function() return sub end,name=function() return sub.." "..tostring(brand) end}
local function weapon()
 w.plus=plus;w.artefact=artefact;w.equipped=equipped;w.is_ranged=true;w.is_melded=false;w.is_identified=identified;w.damage=damage
 return w
end
function get_slot_item_func() return weapon() end
function item_letter() return oldletter end
function weapon_delay() return delay end
function mila_fire_late_preparation() return late end
function undead_or_demon_branch_soon() return false end
function mila_fire_build() return true end
function invisible_ambush_active() return false end
function can_read() return safe end
function hp_is_full() return full end
function teleport_pending() return false end
function mila_retreat_committed() return false end
local scroll={is_identified=true,subtype=function() return "brand weapon" end}
function find_item() return stock>0 and scroll or nil end
function mila_can_use_consumable() return true end
function mila_consumable_count() return stock end
function read_scroll() return true end
function reset_cached_turn_data() end
reset()
late=false;eq(mila_rebrand_reason(weapon(),2),nil,"early draining retained")
late=true;ok(mila_rebrand_reason(weapon(),2),"late draining reroll")
eq(mila_rebrand_reason(weapon(),1),nil,"last reserve retained")
brand="chaos";ok(mila_rebrand_reason(weapon(),1),"chaos overrides reserve")
brand="flaming";eq(mila_rebrand_reason(weapon(),7),nil,"fire retained")
brand="freezing";eq(mila_rebrand_reason(weapon(),7),nil,"frost retained")
brand="heavy";delay=10;eq(mila_rebrand_reason(weapon(),2),nil,"fast heavy retained")
delay=16;ok(mila_rebrand_reason(weapon(),2),"slow heavy reroll")
brand="electrocution";delay=10;eq(mila_rebrand_reason(weapon(),2),nil,"fast electro retained")
delay=14;damage=15;ok(mila_rebrand_reason(weapon(),2),"late slow high damage electro reroll")
brand=nil;sub="shortbow";plus=0;eq(mila_rebrand_reason(weapon(),2),nil,"transition shortbow not branded")
plus=3;ok(mila_rebrand_reason(weapon(),2),"invested shortbow eligible")
sub="longbow";plus=0;ok(mila_rebrand_reason(weapon(),2),"longbow eligible")
artefact=true;eq(mila_rebrand_reason(weapon(),7),nil,"artefact protected")
artefact=false;equipped=false;eq(mila_rebrand_reason(weapon(),7),nil,"reserve weapon protected")
equipped=true;identified=false;eq(mila_rebrand_reason(weapon(),7),nil,"unidentified weapon protected")
identified=true;stock=2;full=false;eq(plan_rebrand_active_ranged_weapon(),false,"injured character waits")
full=true;mb.danger_in_los=true;eq(plan_rebrand_active_ranged_weapon(),false,"combat protected")
mb.danger_in_los=false;ok(plan_rebrand_active_ranged_weapon(),"known scroll queued")
eq(c_choose_brand_weapon(),"a","callback returns exact equipped slot")
oldletter="b";eq(c_choose_brand_weapon(),nil,"changed inventory does not target wrong weapon")
oldletter="a";brand="flaming";stock=1;mila_verify_rebrand()
eq(mb.mila_rebrand_retry,nil,"verified brand and stock")
eq(plan_rebrand_active_ranged_weapon(),false,"no repeated roll after success")
brand="chaos";ok(plan_rebrand_active_ranged_weapon(),"chaos with last scroll")
mila_verify_rebrand();ok(mb.mila_rebrand_retry>turn,"failed transaction bounded")
eq(plan_rebrand_active_ranged_weapon(),false,"failure cooldown")
mb.mila_rebrand_retry=nil;mb.mila_rebrand_pending=nil
eq(c_choose_brand_weapon(),nil,"manual read does not force target")
mb.mila_consumable_pending={class="scroll",key="scroll:name:labelled test"}
eq(c_choose_brand_weapon(),"a","unknown read safe chaos target")
print("PASS "..n.." shop/cache/rebrand assertions")
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"test.lua"; p.write_text("\n".join(code)+"\n"+harness)
 subprocess.run(["luajit",str(p)],check=True)


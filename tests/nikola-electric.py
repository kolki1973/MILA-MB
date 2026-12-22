"""Regression coverage for the targeted electric defence and safe preparation."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="mila_visible_nikola mila_electricity_protected mila_nikola_reserve_weapon mila_nikola_potion_available mila_shoals_electric_preparation_needed plan_mila_shoals_electric_preparation plan_mila_nikola_protection".split()
code=[]
for n in names:
 m=re.search(r"^function "+n+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
 assert m,n
 code.append(m.group())
h=r'''
local n=0
local function eq(a,b,msg) n=n+1;if a~=b then error(msg..": "..tostring(a).." != "..tostring(b),2) end end
local turn,build,temp,perm,sight,drinkable,potion,pending,confused,swap,heal,escape
local actions,stock,worn,blocked,shield,foe
local function item(name,rElec,skill)
 return {name=function()return name end,props={rElec=rElec},weap_skill=skill,is_identified=true,slot=1,hands=2,value=10}
end
local crossbow=item("crossbow",0,"Ranged Weapons");crossbow.equipped=true
local bow=item("bow",1,"Ranged Weapons");bow.slot=6
local axe=item("axe",1,"Axes");axe.value=30
local function reset()
 turn=1000;build=true;temp=false;perm=0;sight=true;drinkable=true;potion=true;pending=false;confused=false;swap=true;heal=0;escape=0
 actions={};stock={bow,axe};worn=crossbow;blocked=false;shield=false;foe="Nikola"
 mb={danger_in_los=true,position_is_safe=true,enemy_list={{name=function()return foe end,pos=function()return {x=2,y=2} end}}}
 where="Shoals:1";where_branch="Shoals";goal_branch="Shoals";c_persist={}
 bow.is_identified=true;bow.props={rElec=1};crossbow.fragile=false;bow.unswap=false
end
you={turns=function()return turn end,extra_resistant=function()return temp end,
 see_cell_no_trans=function()return sight end,teleporting=function()return pending end,confused=function()return confused end}
function mila_fire_build()return build end
function player_property(prop) if prop=="rElec" then return perm else return prop=="Int" and 1 or 20 end end
function unable_to_swap_weapons()return not swap end
function get_weapon()return worn end
function can_swap_item()return swap end
function weapon_is_fragile(it)return it.fragile end
function inventory_slot_iter()local i=0;return function()i=i+1;return stock[i] end end
function item_property(prop,it)return it and it.props[prop] or 0 end
function mila_hunter_gear_allowed(it)return it.weap_skill=="Ranged Weapons" end
function item_is_unswappable(it)return it.unswap end
function get_shield()return shield end
function mila_preserves_branch_resistances()return true end
function weapon_value(it)return it.value end
function can_drink()return drinkable end
function find_item()return potion and {} or nil end
function mila_can_use_consumable(it)return it~=nil and not blocked end
function teleport_pending()return pending end
function drink_by_name(n)table.insert(actions,"drink:"..n);return true end
function say()end
function magic(keys)table.insert(actions,keys)end
function item_letter(it)return string.char(97+it.slot)end
function count_item(c,n)return c=="scroll" and escape or heal end
function invisible_ambush_active()return false end
reset();eq(plan_mila_nikola_protection(),true,"visible Nikola resistance potion")
eq(actions[1],"drink:resistance","potion before weaker weapon or offensive action")
eq(plan_mila_nikola_protection(),false,"single attempt per turn")
reset();temp=true;eq(plan_mila_nikola_protection(),false,"temporary resistance sufficient")
reset();perm=1;eq(plan_mila_nikola_protection(),false,"permanent resistance sufficient")
reset();potion=false;eq(plan_mila_nikola_protection(),true,"fallback rElec launcher")
eq(actions[1],"wg","known ranged reserve not stronger axe")
eq(mb.mila_nikola_weapon_hold.until_turn,1012,"brief weapon hold")
reset();blocked=true;eq(plan_mila_nikola_protection(),true,"blocked potion falls back to weapon")
reset();potion=false;crossbow.fragile=true;eq(plan_mila_nikola_protection(),false,"do not destroy fragile primary")
reset();potion=false;bow.props.Int=-1;eq(plan_mila_nikola_protection(),false,"do not cause stat zero")
reset();potion=false;bow.is_identified=false;eq(plan_mila_nikola_protection(),false,"no unknown weapon")
reset();potion=false;shield=true;eq(plan_mila_nikola_protection(),false,"no conflicting shield")
reset();potion=false;swap=false;eq(plan_mila_nikola_protection(),false,"no illegal swap")
reset();foe="merfolk";eq(plan_mila_nikola_protection(),false,"unrelated foe")
reset();sight=false;eq(plan_mila_nikola_protection(),false,"no visible Nikola")
reset();pending=true;eq(plan_mila_nikola_protection(),false,"don't interrupt teleport")
reset();build=false;eq(plan_mila_nikola_protection(),false,"other builds unchanged")
reset();mb.danger_in_los=false;eq(plan_mila_shoals_electric_preparation(),true,"safe scarce Shoals pre-equips rElec")
eq(actions[1],"wg","verified wield command");eq(plan_mila_shoals_electric_preparation(),false,"bounded retry")
reset();mb.danger_in_los=false;stock={};eq(plan_mila_shoals_electric_preparation(),false,"no mandatory equipment stop")
reset();mb.danger_in_los=false;heal=2;escape=2;eq(plan_mila_shoals_electric_preparation(),false,"normal fully stocked Shoals unchanged")
reset();mb.danger_in_los=false;where_branch="D";goal_branch="D";eq(plan_mila_shoals_electric_preparation(),false,"outside Shoals unchanged")
reset();mb.danger_in_los=false;perm=1;eq(plan_mila_shoals_electric_preparation(),false,"other permanent rElec sufficient")
reset();mb.danger_in_los=false;c_persist.mila_nikola_killed_turn=turn-1
eq(plan_mila_shoals_electric_preparation(),true,"keep fast protected launcher within understocked Shoals")
reset();mb.danger_in_los=false;c_persist.mila_nikola_killed_turn=turn-1;where_branch="Lair"
eq(plan_mila_shoals_electric_preparation(),false,"confirmed kill releases preparation outside Shoals")
reset();mb.danger_in_los=false;c_persist.mila_nikola_killed_turn=turn+1
eq(plan_mila_shoals_electric_preparation(),true,"future-timeline kill cannot disable protection")
print("PASS "..n.." Nikola electrical defence assertions")
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"test.lua";p.write_text("\n".join(code)+"\n"+h)
 subprocess.run(["luajit",str(p)],check=True)

"""Regression: confirmed emergency ascents, bounded priest cover and defense."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="""mila_retreat_stair_allowed go_upstairs mila_confirm_emergency_stair_escape
mila_prefer_smite_cover mila_isolated_priest_defense""".split()
code=[]
for name in names:
    m=re.search(r"^function "+name+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
    assert m,name
    code.append(m.group())
harness=r'''
local n=0
local function check(x,msg) n=n+1;assert(x,"FAIL "..msg) end
local function p(x,y)return{x=x,y=y}end
local turn,hp,maxhp,feat=100,70,100,"stone_stairs_up_i"
local source,landing,explored={feat=3,safe=true},{feat=3,safe=true,threat=0},true
local reverse,keys,confirmed=nil,0,0
local conf,caught,tele,constr,attackUnsafe,stock=false,false,false,false,false,0
local foe,other={},{ }
local clear,damage,shots=true,0,0
where="D:7";where_branch="D";where_depth=7
const={origin=p(0,0),dir={up=-1,down=1},explore={reachable=3,explored=4},attack={launcher=1}}
mb={danger_in_los=true,door_crowd_level=where,door_crowd_started=90,enemy_list={foe,other,other},map_pos=p(10,10)}
you={turns=function()return turn end,hp=function()return hp,maxhp end,confused=function()return conf end,caught=function()return caught end,constricted=function()return constr end,teleporting=function()return tele end}
view={feature_at=function(x,y)if x==0 and y==0 then return feat else return "floor" end end}
function make_level(b,d)return b..":"..d end
function mila_stair_destination(b,d,f)if f:match("^stone_stairs_up") then return b,d-1,-1 end end
function stone_stairs_type(f)if f:match("^stone_stairs_up") then return -1,"i" end end
function mila_recent_reverse_escape()return reverse end
function hp_is_low(pct)return hp<=maxhp*pct/100 end
function get_stairs()return source end
function get_destination_stairs()return landing end
function autoexplored_level()return explored end
function mila_autonomy_note()end
function magic()keys=keys+1 end
function record_emergency_stair_escape(e)confirmed=confirmed+1;check(e.depth==7 and e.turn==100,"source snapshot retained") end
function say()end
function teleport_pending()return tele end
function using_ranged_weapon()return true end
function unable_to_shoot()return false end
function dangerous_to_attack()return attackUnsafe end
function friendly_butterflies_visible()return false end
function invisible_ambush_active()return false end
function count_item()return stock end
function foe:name()return "orc priest" end
function foe:pos()return p(-2,0) end
function foe:is_ranged()return true end
function foe:damage_level()return damage end
function foe:player_can_attack()return clear end
function other:name()return "orc" end
function other:pos()return p(2,0) end
function other:is_ranged()return true end
function hash_position(p)return p.x*100+p.y end
function player_has_line_of_fire()return clear end
function get_attack()return{type=1}end
function assess_ranged_target(a,pos)return {hit=1,positions={[hash_position(pos)]=true}}end
function shoot_launcher()shots=shots+1;return true end
local cover,blocked,newfrontier,water=true,false,false,false
local step,side=p(1,0),p(0,1)
function cell_see_cell(f,x)if x.x==0 and x.y==1 then return not cover end return true end
function emergency_retreat_step_risk(x)return blocked and x==side and 20 or 0 end
function emergency_retreat_step_ok(x)return not (blocked and x==side) end
function get_monster_at()return nil end
function position_sum(a,b)return p(a.x+b.x,a.y+b.y)end
function map_is_traversable_at()return true end
function map_has_adjacent_unseen_at(c)return newfrontier and c.y==11 end
function in_water_at(x)return water and x==side end
function adjacent_iter()local a={step,side};local i=0;return function()i=i+1;return a[i]end end
local dist=9
function get_distance_map()return{excluded_map={[11]={[10]=8},[10]={[11]=dist}}}end
'''
cases=r'''
check(mila_retreat_stair_allowed(feat),"active crowd can escape to explored floor on unpaired ordinary stair")
explored=false;check(not mila_retreat_stair_allowed(feat),"unexplored upper floor still blocked")
check(not go_upstairs(false,true) and keys==0 and not mb.mila_emergency_ascent_pending,"refused stair cannot count")
explored=true;landing.safe=false;check(not mila_retreat_stair_allowed(feat),"known unsafe landing rejected")
landing.safe=true;landing.threat=1;check(not mila_retreat_stair_allowed(feat),"known threat rejected")
landing.threat=0;hp=100;check(not mila_retreat_stair_allowed(feat),"full HP not forced unknown stair")
hp=70;mb.door_crowd_level=nil;check(not mila_retreat_stair_allowed(feat),"no retreat intent, no new exception")
mb.door_crowd_level=where;mb.enemy_list={foe};check(not mila_retreat_stair_allowed(feat),"lone foe not enough for unpaired escape")
mb.enemy_list={foe,other,other};reverse={arrived=99};check(not mila_retreat_stair_allowed(feat),"recent reverse still blocked")
reverse=nil
check(go_upstairs(false,true) and keys==1 and confirmed==0,"queued ascent not yet counted")
mila_confirm_emergency_stair_escape(100);check(confirmed==0 and mb.mila_emergency_ascent_pending,"same-turn pending")
mila_confirm_emergency_stair_escape(101);check(confirmed==0 and not mb.mila_emergency_ascent_pending,"failed transition discarded")
check(go_upstairs(false,true) and keys==2,"retry allowed")
where="D:6";where_depth=6;feat="stone_stairs_down_i"
mila_confirm_emergency_stair_escape(102);check(confirmed==1,"actual paired ascent counted")
mila_confirm_emergency_stair_escape(103);check(confirmed==1,"no duplicate")
local route={dest=p(15,15)}
mb.enemy_list={foe}
local q,d,c=mila_prefer_smite_cover(route,step,8,{})
check(q.x==0 and q.y==1 and d==9 and c,"cover with bounded detour")
dist=10;q=mila_prefer_smite_cover(route,step,8,{});check(q==step,"longer detour rejected")
dist=9;blocked=true;q=mila_prefer_smite_cover(route,step,8,{});check(q==step,"unsafe cover rejected")
blocked=false;newfrontier=true;q=mila_prefer_smite_cover(route,step,8,{});check(q==step,"frontier rejected")
newfrontier=false;q=mila_prefer_smite_cover(route,step,8,{previous_pos=1011});check(q==step,"reverse step rejected")
water=true;q=mila_prefer_smite_cover(route,step,8,{});check(q==step,"no water detour")
water=false;q=mila_prefer_smite_cover(route,step,2,{});check(q==step,"near stair remains priority")
local state={}
hp=45
check(not mila_isolated_priest_defense(side,8,state),"real cover beats shot")
check(not mila_isolated_priest_defense(step,4,state),"near stair beats shot")
stock=1;check(not mila_isolated_priest_defense(step,8,state),"available emergency stock prevents exception")
stock=0;tele=true;check(not mila_isolated_priest_defense(step,8,state),"pending teleport protected")
tele=false;mb.enemy_list={foe,other};check(not mila_isolated_priest_defense(step,8,state),"no fresh crowd duel")
mb.enemy_list={foe};clear=false;check(not mila_isolated_priest_defense(step,8,state),"blocked shot rejected")
clear=true;check(mila_isolated_priest_defense(step,8,state),"isolated exposed priest shot")
check(not mila_isolated_priest_defense(step,8,state),"one shot per turn")
turn=turn+1;check(mila_isolated_priest_defense(step,8,state),"second shot")
turn=turn+1;check(mila_isolated_priest_defense(step,8,state),"third shot")
turn=turn+1;check(not mila_isolated_priest_defense(step,8,state),"no-progress limit")
damage=1;check(mila_isolated_priest_defense(step,8,state),"observed wound allows follow-up")
damage=2;turn=turn+1;check(mila_isolated_priest_defense(step,8,state),"fifth shot")
damage=3;turn=turn+1;check(mila_isolated_priest_defense(step,8,state),"sixth shot")
damage=4;turn=turn+1;check(not mila_isolated_priest_defense(step,8,state),"absolute shot limit")
print("PASS "..n.." confirmed-stair/priest defence assertions")
'''
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"test.lua"
    p.write_text(harness+"\n"+"\n".join(code)+"\n"+cases)
    subprocess.run(["luajit",str(p)],check=True)

